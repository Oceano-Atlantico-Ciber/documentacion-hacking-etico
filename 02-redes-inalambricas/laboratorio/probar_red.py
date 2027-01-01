"""Pone en marcha una red con un hostapd.conf, intenta conectarse de tres formas y la ataca.

    python3 probar_red.py hostapd.conf          (la contraseña, en la variable CLAVE_WIFI)
    python3 probar_red.py hostapd.conf --json   (lo mismo, para pruebas.py y el corrector)
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import radio

TMP = Path("/tmp/probar-red")
VARIABLE = "${CLAVE_WIFI}"
# Cómo intenta conectarse cada equipo: gestión de claves y PMF (0, no lo admite; 1, si se puede; 2, lo exige)
EQUIPOS = {"wpa3": ("SAE", 2), "wpa3_sin_pmf": ("SAE", 0), "wpa2": ("WPA-PSK WPA-PSK-SHA256", 1)}


def orden(*args: str) -> str:
    return subprocess.run(args, capture_output=True, text=True, timeout=30).stdout


def conectado(tarjeta: str) -> bool:
    return "wpa_state=COMPLETED" in orden("wpa_cli", "-p", str(TMP), "-i", tarjeta, "status")


def conectar(tarjeta: str, nombre: str, clave: str, gestion: str, pmf: int) -> None:
    conf = TMP / f"{tarjeta}.conf"
    conf.write_text(f'ctrl_interface={TMP}\nnetwork={{\nssid="{nombre}"\nkey_mgmt={gestion}\nieee80211w={pmf}\n'
                    f'psk="{clave}"\n}}\n')
    subprocess.Popen(["wpa_supplicant", "-i", tarjeta, "-c", str(conf)],
                     stdout=open(TMP / f"{tarjeta}.log", "w"), stderr=subprocess.STDOUT)


def cortes(tarjeta: str) -> int:
    return (TMP / f"{tarjeta}.log").read_text(errors="replace").count("CTRL-EVENT-DISCONNECTED")


def probar(fichero: str, clave: str) -> dict:
    TMP.mkdir(parents=True, exist_ok=True)
    ap, monitor, *libres = radio.crear(2 + len(EQUIPOS))
    conf = TMP / "hostapd.conf"
    conf.write_text(Path(fichero).read_text(encoding="utf-8").replace(VARIABLE, clave), encoding="utf-8")
    salida = TMP / "hostapd.log"
    red = subprocess.Popen(["hostapd", "-i", ap, str(conf)], stdout=salida.open("w"), stderr=subprocess.STDOUT)
    limite = time.monotonic() + 8
    while "AP-ENABLED" not in salida.read_text(errors="replace"):
        if red.poll() is not None or time.monotonic() > limite:
            red.kill()
            return {"arranca": False, "error": [x for x in salida.read_text(errors="replace").splitlines() if x.strip()][:3]}
        time.sleep(0.2)
    info = {x.split()[0]: x.split(None, 1)[1] for x in orden("iw", "dev", ap, "info").splitlines() if len(x.split()) > 1}
    nombre, canal = info.get("ssid", ""), int(info.get("channel", "0").split()[0])
    tarjetas = dict(zip(EQUIPOS, libres))
    for equipo, (gestion, pmf) in EQUIPOS.items():
        conectar(tarjetas[equipo], nombre, clave, gestion, pmf)
    limite = time.monotonic() + 9
    entran: dict[str, bool] = {}
    while time.monotonic() < limite and len(entran) < len(EQUIPOS):
        entran |= {e: True for e, t in tarjetas.items() if e not in entran and conectado(t)}
        time.sleep(0.5)
    resultado = {"arranca": True, "nombre": nombre, "canal": canal, **{e: e in entran for e in EQUIPOS}}
    victima = next((t for e, t in tarjetas.items() if e in entran), None)
    if victima:  # el ataque de desconexión, contra el primer equipo que ha podido entrar
        antes = cortes(victima)
        for args in (("ip", "link", "set", monitor, "down"), ("iw", "dev", monitor, "set", "type", "monitor"),
                     ("ip", "link", "set", monitor, "up"), ("iw", "dev", monitor, "set", "channel", str(canal))):
            orden(*args)
        bssid = Path(f"/sys/class/net/{ap}/address").read_text().strip()
        orden("aireplay-ng", "--deauth", "3", "-a", bssid, monitor)
        time.sleep(1)
        resultado["desconecta"] = cortes(victima) > antes
    red.kill()
    return resultado


def main(argv: list[str]) -> int:
    clave = os.environ.get("CLAVE_WIFI", "")
    if "--json" not in argv and len(clave) < 20:
        print("Escribe en el fichero .env una contraseña de 20 caracteres o más: CLAVE_WIFI=...")
        return 1
    r = probar(argv[0], clave)
    if "--json" in argv:
        print(json.dumps(r))
        return 0
    if not r["arranca"]:
        print("La red no arranca con tu hostapd.conf. Esto es lo que dice hostapd:", *r["error"], sep="\n  ")
        return 1
    print(f"Red «{r['nombre']}» en el canal {r['canal']}\n")
    for bien, si_bien, si_mal in (
            (r["wpa3"], "Un equipo con WPA3 puede entrar.", "Un equipo con WPA3 no puede entrar."),
            (not r["wpa3_sin_pmf"], "Un equipo con WPA3, pero sin PMF, no puede entrar.", "Un equipo con WPA3, pero sin PMF, puede entrar."),
            (not r["wpa2"], "Un equipo con WPA2 no puede entrar.", "Un equipo con WPA2 puede entrar."),
            (not r.get("desconecta"), "El ataque de desconexión no echa a nadie.", "El ataque de desconexión echa a los equipos.")):
        print(f"  ✓ {si_bien}" if bien else f"  ✗ {si_mal}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
