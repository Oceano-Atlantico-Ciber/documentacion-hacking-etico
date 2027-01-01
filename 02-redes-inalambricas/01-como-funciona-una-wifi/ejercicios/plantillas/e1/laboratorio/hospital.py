"""Pone en el aire las redes del laboratorio y deja una tarjeta libre, wlan0, para el auditor.

Las redes viven en un espacio de red aparte: el auditor solo puede conocerlas escuchando.
"""

from __future__ import annotations

import base64
import json
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path

import radio

TMP = Path("/run/hospital")


def orden(*args: str) -> str:
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def punto_de_acceso(tarjeta: str, red: dict) -> None:
    orden("ip", "link", "set", tarjeta, "address", red["bssid"])
    conf = TMP / f"{tarjeta}.conf"
    lineas = [f"interface={tarjeta}", f"ssid={red['nombre']}", "hw_mode=g", f"channel={red['canal']}"]
    if clave := red.get("clave"):
        lineas += ["wpa=2", "wpa_key_mgmt=WPA-PSK", "rsn_pairwise=CCMP", f"wpa_passphrase={clave}"]
    conf.write_text("\n".join(lineas) + "\n")
    orden("hostapd", "-B", str(conf))


def cliente(tarjeta: str, mac: str, red: dict) -> None:
    orden("ip", "link", "set", tarjeta, "address", mac)
    conf = TMP / f"{tarjeta}.conf"
    clave = f'psk="{red["clave"]}"' if "clave" in red else "key_mgmt=NONE"
    conf.write_text(f'network={{\nssid="{red["nombre"]}"\n{clave}\n}}\n')
    subprocess.Popen(["wpa_supplicant", "-i", tarjeta, "-c", str(conf)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def emitir(tarjetas: list[str]) -> None:
    """Cada cliente manda algo de tráfico, como haría un equipo encendido."""
    enchufes = {}
    while True:
        for t in tarjetas:
            try:
                if t not in enchufes:
                    enchufes[t] = socket.socket(socket.AF_PACKET, socket.SOCK_RAW)
                    enchufes[t].bind((t, 0))
                mac = enchufes[t].getsockname()[4]
                enchufes[t].send(b"\xff" * 6 + mac + b"\x88\xb5" + b"hospital" * 8)
            except OSError:
                pass  # todavía no está conectado
        time.sleep(0.1)


def main() -> None:
    redes = json.loads(base64.b64decode(Path("/laboratorio/redes.dat").read_text()))
    for red in redes:
        if not red["abierta"]:
            red["clave"] = secrets.token_hex(16)  # en esta práctica no hace falta entrar en ninguna red
    TMP.mkdir(parents=True, exist_ok=True)
    libre, *resto = radio.crear(1 + len(redes) + sum(len(r["macs_clientes"]) for r in redes))
    if libre != "wlan0":
        orden("ip", "link", "set", libre, "name", "wlan0")
    hospital = subprocess.Popen(["unshare", "--net", sys.executable, __file__, "redes", *resto], stdin=subprocess.PIPE)
    time.sleep(1)
    for t in resto:
        fisica = Path(f"/sys/class/net/{t}/phy80211/name").read_text().strip()
        orden("iw", "phy", fisica, "set", "netns", str(hospital.pid))
    hospital.stdin.write(json.dumps(redes).encode())
    hospital.stdin.close()
    sys.exit(hospital.wait())


def en_el_aire(tarjetas: list[str]) -> None:
    redes = json.loads(sys.stdin.read())
    libres, clientes = iter(tarjetas), []
    for red in redes:
        punto_de_acceso(next(libres), red)
    for red in redes:
        for mac in red["macs_clientes"]:
            clientes.append(next(libres))
            cliente(clientes[-1], mac, red)
    print("Laboratorio en marcha: tu tarjeta es wlan0.", flush=True)
    emitir(clientes)


if __name__ == "__main__":
    en_el_aire(sys.argv[2:]) if sys.argv[1:2] == ["redes"] else main()
