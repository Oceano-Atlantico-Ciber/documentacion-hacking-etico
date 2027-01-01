"""Escribe una captura como la que habría hecho tu tarjeta, para los equipos que no pueden simular la Wi-Fi."""

from __future__ import annotations

import base64
import json
import struct
import sys
from pathlib import Path

RADIO = struct.pack("<BBHI", 0, 0, 8, 0)  # cabecera de radio vacía
TODOS = b"\xff" * 6
LLC = bytes.fromhex("aaaa0300000088b5")  # dice qué lleva dentro un mensaje sin cifrar


def mac(texto: str) -> bytes:
    return bytes.fromhex(texto.replace(":", ""))


def baliza(red: dict, n: int) -> bytes:
    """El anuncio que un punto de acceso repite varias veces por segundo."""
    nombre = red["nombre"].encode()
    datos = struct.pack("<QHH", n * 102400, 100, 0x0001 if red["abierta"] else 0x0011)
    datos += bytes([0, len(nombre)]) + nombre + b"\x01\x08\x82\x84\x8b\x96\x0c\x12\x18\x24" + bytes([3, 1, red["canal"]])
    if not red["abierta"]:
        datos += bytes.fromhex("30140100000fac040100000fac040100000fac020000")
    ap = mac(red["bssid"])
    return b"\x80\x00\x00\x00" + TODOS + ap + ap + struct.pack("<H", (n % 4096) << 4) + datos


def trafico(red: dict, cliente: str, n: int) -> bytes:
    """Un mensaje de un cliente a su punto de acceso."""
    cifrado = b"" if red["abierta"] else struct.pack("<HBBI", n + 1, 0, 0x20, 0)
    tipo = b"\x08\x01" if red["abierta"] else b"\x08\x41"
    return tipo + b"\x00\x00" + mac(red["bssid"]) + mac(cliente) + TODOS + struct.pack("<H", (n % 4096) << 4) + cifrado + LLC + bytes(56)


def main(destino: str) -> None:
    redes = json.loads(base64.b64decode(Path("/laboratorio/redes.dat").read_text()))
    with open(destino, "wb") as f:
        f.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 127))
        for n in range(60):
            for i, red in enumerate(redes):
                tramas = [baliza(red, n)] + [trafico(red, c, n) for c in red["macs_clientes"]]
                for trama in tramas:
                    f.write(struct.pack("<IIII", 1_800_000_000 + n // 10, n % 10 * 100_000 + i, len(RADIO + trama), len(RADIO + trama)) + RADIO + trama)


if __name__ == "__main__":
    main(sys.argv[1])
