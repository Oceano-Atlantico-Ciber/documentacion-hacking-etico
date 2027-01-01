"""Escribe una captura de red (.pcap) con las conversaciones que se le dan, como si se hubieran oído en el cable.

    python3 captura.py trafico.dat captura.pcap
"""

from __future__ import annotations

import base64
import json
import struct
import sys
from pathlib import Path

INICIO = 1_800_000_000


def suma(datos: bytes) -> int:
    datos += b"\0" * (len(datos) % 2)
    s = sum(struct.unpack(f"!{len(datos) // 2}H", datos))
    while s >> 16:
        s = (s & 0xFFFF) + (s >> 16)
    return ~s & 0xFFFF


def ip(texto: str) -> bytes:
    return bytes(map(int, texto.split(".")))


def mac(texto: str) -> bytes:
    return b"\x02\x42" + ip(texto)


def trama(origen: str, destino: str, protocolo: int, datos: bytes) -> bytes:
    cabecera = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(datos), 0, 0x4000, 64, protocolo, 0, ip(origen), ip(destino))
    cabecera = cabecera[:10] + struct.pack("!H", suma(cabecera)) + cabecera[12:]
    return mac(destino) + mac(origen) + b"\x08\x00" + cabecera + datos


def tcp(a: tuple[str, int], b: tuple[str, int], numero: int, acuse: int, marcas: int, datos: bytes = b"") -> bytes:
    segmento = struct.pack("!HHIIBBHHH", a[1], b[1], numero, acuse, 0x50, marcas, 64240, 0, 0) + datos
    falsa = ip(a[0]) + ip(b[0]) + struct.pack("!BBH", 0, 6, len(segmento))
    return trama(a[0], b[0], 6, segmento[:16] + struct.pack("!H", suma(falsa + segmento)) + segmento[18:])


def conversacion(c: dict) -> list[bytes]:
    """Saludo, mensajes (los que empiezan por > van al servidor) y despedida."""
    a, b = (c["cliente"], c["puerto_cliente"]), (c["servidor"], c["puerto"])
    x, y = 1000, 5000
    sale = [tcp(a, b, x, 0, 0x02), tcp(b, a, y, x + 1, 0x12), tcp(a, b, x + 1, y + 1, 0x10)]
    x, y = x + 1, y + 1
    for sentido, texto in c["mensajes"]:
        datos = base64.b64decode(texto)
        if sentido == ">":
            sale += [tcp(a, b, x, y, 0x18, datos), tcp(b, a, y, x + len(datos), 0x10)]
            x += len(datos)
        else:
            sale += [tcp(b, a, y, x, 0x18, datos), tcp(a, b, x, y + len(datos), 0x10)]
            y += len(datos)
    return sale + [tcp(a, b, x, y, 0x11), tcp(b, a, y, x + 1, 0x11), tcp(a, b, x + 1, y + 1, 0x10)]


def captura(conversaciones: list[dict]) -> bytes:
    """Mezcla las conversaciones por turnos, como pasa en una red de verdad."""
    sale = [struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1)]
    colas = [conversacion(c) for c in conversaciones]
    n = 0
    for vuelta in range(max(map(len, colas)) + len(colas)):
        for i, cola in enumerate(colas):
            if 0 <= (turno := vuelta - i // 3) < len(cola):
                sale.append(struct.pack("<IIII", INICIO + n // 50, n % 50 * 20_000, len(cola[turno]), len(cola[turno])) + cola[turno])
                n += 1
    return b"".join(sale)


if __name__ == "__main__":
    Path(sys.argv[2]).write_bytes(captura(json.loads(base64.b64decode(Path(sys.argv[1]).read_text()))["conversaciones"]))
