"""El sensor Wi-Fi del hospital: escucha con la tarjeta sensor0 y escribe una línea JSON por cada trama que interesa.

    python3 /laboratorio/sensor.py 40 > directo.jsonl      (40 segundos)
"""

from __future__ import annotations

import json
import socket
import struct
import subprocess
import sys
import time

TARJETA = "sensor0"
TIPOS = {8: "baliza", 12: "desautenticacion"}


def leer(datos: bytes) -> dict | None:
    """Lo que dice una trama: delante van los datos de radio (radiotap) y detrás la trama 802.11."""
    trama = datos[struct.unpack_from("<H", datos, 2)[0]:]
    if len(trama) < 26 or trama[0] & 0x0C or trama[0] >> 4 not in TIPOS:
        return None
    destino, origen, bssid = (":".join(f"{b:02x}" for b in trama[i:i + 6]) for i in (4, 10, 16))
    r = {"tipo": TIPOS[trama[0] >> 4], "bssid": bssid}
    if r["tipo"] == "desautenticacion":
        return {**r, "origen": origen, "destino": destino}
    pos = 36
    while pos + 2 <= len(trama):
        campo, largo = trama[pos], trama[pos + 1]
        valor = trama[pos + 2:pos + 2 + largo]
        if campo == 0:
            r["nombre"] = valor.decode("utf-8", "replace")
        elif campo == 3 and valor:
            r["canal"] = valor[0]
        pos += 2 + largo
    return r if "nombre" in r and "canal" in r else None


def main(segundos: float) -> None:
    s = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.htons(3))
    s.bind((TARJETA, 0))
    s.settimeout(0.05)
    inicio, salto, canal, vistas = time.monotonic(), 0.0, 0, {}
    while (ahora := time.monotonic() - inicio) < segundos:
        if ahora >= salto:  # recorre los canales, un cuarto de segundo en cada uno
            canal, salto = canal % 11 + 1, ahora + 0.25
            subprocess.run(["iw", "dev", TARJETA, "set", "channel", str(canal)], capture_output=True)
        try:
            t = leer(s.recv(4096))
        except TimeoutError:
            continue
        if t is None:
            continue
        if t["tipo"] == "baliza":  # un punto de acceso manda diez por segundo: con una cada dos segundos basta
            clave = (t["bssid"], t["nombre"], t["canal"])
            if ahora - vistas.get(clave, -9) < 2:
                continue
            vistas[clave] = ahora
        print(json.dumps({"segundo": round(ahora, 3), **t}), flush=True)


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 40)
