"""Un servidor del hospital: crea sus cuentas y sus ficheros y abre sus puertos.

Arranca como administrador. El auditor entra con su propia cuenta, que no puede leer esta carpeta.
"""

from __future__ import annotations

import base64
import json
import os
import selectors
import socket
from pathlib import Path


def crear_usuarios(usuarios: list[dict]) -> None:
    with open("/etc/passwd", "a", encoding="utf-8") as f:
        for n, u in enumerate(usuarios, start=2001):
            f.write(f"{u['nombre']}:x:{n}:{n}:{u['descripcion']}:/home/{u['nombre']}:{u['programa']}\n")


def crear_ficheros(ficheros: list[dict]) -> None:
    for n, x in enumerate(ficheros):
        ruta = Path(x["ruta"])
        ruta.parent.mkdir(parents=True, exist_ok=True)
        if x["tipo"] == "carpeta":
            ruta.mkdir(exist_ok=True)
        else:
            ruta.write_text(f"Hospital Valdesol: {ruta.name}\n", encoding="utf-8")
        ruta.chmod(int(x["permisos"], 8))
        os.chown(ruta, 2001 + n % 3, 2001 + n % 3)


def atender(puertos: list[dict]) -> None:
    oyentes = selectors.DefaultSelector()
    for x in puertos:
        s = socket.socket()
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((x["direccion"], x["puerto"]))
        s.listen()
        oyentes.register(s, selectors.EVENT_READ)
    print("Servidor en marcha.", flush=True)
    while True:
        for clave, _ in oyentes.select():
            conexion, _ = clave.fileobj.accept()
            conexion.close()


def main() -> None:
    datos = json.loads(base64.b64decode(Path(__file__).with_name("servidor.dat").read_text()))
    os.umask(0o022)
    if not Path("/run/preparado").exists():  # si el contenedor se vuelve a encender, las cuentas ya están
        crear_usuarios(datos["usuarios"])
        crear_ficheros(datos["ficheros"])
        Path("/run/preparado").touch()
    atender(datos["puertos"])


if __name__ == "__main__":
    main()
