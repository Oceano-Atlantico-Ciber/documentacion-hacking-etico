"""Crea tarjetas Wi-Fi simuladas con mac80211_hwsim, el simulador de Wi-Fi del propio Linux."""

from __future__ import annotations

import os
import socket
import struct
import subprocess
import sys

AYUDA = ("Este equipo no tiene el simulador de Wi-Fi. En Windows, cierra Docker Desktop, ejecuta «wsl --update» "
         "en PowerShell y vuelve a abrirlo. Si sigue igual, usa la captura preparada, como explica el enunciado.")


def cargar() -> int:
    """Carga el simulador en el Linux de Docker. Solo hace falta una vez por arranque."""
    if os.path.exists("/sys/module/mac80211_hwsim"):
        print("El simulador de Wi-Fi ya estaba cargado.")
        return 0
    r = subprocess.run(["modprobe", "mac80211_hwsim", "radios=0"], capture_output=True, text=True)
    print("Simulador de Wi-Fi cargado." if r.returncode == 0 else f"{AYUDA}\n({r.stderr.strip()})")
    return r.returncode


def _atributo(tipo: int, valor: bytes) -> bytes:
    return struct.pack("HH", 4 + len(valor), tipo) + valor + b"\0" * (-len(valor) % 4)


def _pedir(s: socket.socket, familia: int, orden: int, cuerpo: bytes = b"") -> bytes:
    mensaje = struct.pack("BBH", orden, 1, 0) + cuerpo
    s.send(struct.pack("IHHII", 16 + len(mensaje), familia, 5, 1, 0) + mensaje)
    return s.recv(65536)


def crear(cuantas: int) -> list[str]:
    """Crea esas tarjetas en la red de este contenedor y devuelve sus nombres."""
    antes = set(os.listdir("/sys/class/net"))
    with socket.socket(socket.AF_NETLINK, socket.SOCK_RAW, 16) as s:
        s.bind((0, 0))
        respuesta = _pedir(s, 16, 3, _atributo(2, b"MAC80211_HWSIM\0"))
        familia, pos = 0, 20
        while pos + 4 <= len(respuesta) and not familia:
            largo, tipo = struct.unpack_from("HH", respuesta, pos)
            if largo < 4:
                break
            if tipo == 1:
                familia = struct.unpack_from("H", respuesta, pos + 4)[0]
            pos += (largo + 3) & ~3
        if not familia:
            sys.exit(AYUDA)
        for _ in range(cuantas):
            _pedir(s, familia, 4)
    nuevas = set(os.listdir("/sys/class/net")) - antes
    return sorted(nuevas, key=lambda n: int(n.removeprefix("wlan")))


if __name__ == "__main__":
    sys.exit(cargar())
