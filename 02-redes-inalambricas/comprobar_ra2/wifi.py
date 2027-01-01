"""Un contenedor con una tarjeta Wi-Fi simulada, para probar lo que entrega el alumno.

La imagen es siempre la de la plantilla del curso, nunca la que haya en el repositorio del alumno.
"""

from __future__ import annotations

import time
from contextlib import contextmanager
from typing import Iterator, Sequence

import preparar as p

from .base import Fallo
from .contenedores import LIMITES, MARCA, Salida, docker, exigir_docker

TIPOS = {"infraestructura": "managed", "adhoc": "IBSS", "monitor": "monitor"}
CREAR = ("import radio, subprocess, sys, time; t = radio.crear(1)[0]; "
         "t == sys.argv[1] or subprocess.run(['ip', 'link', 'set', t, 'name', sys.argv[1]], check=True); "
         "print('lista', flush=True); time.sleep(600)")


class SinRadio(Exception):
    """Este equipo no puede simular la Wi-Fi: no es un fallo del alumno."""


class Tarjeta:
    def __init__(self, contenedor: str, nombre: str):
        self.contenedor, self.nombre = contenedor, nombre

    def ejecutar(self, *orden: str) -> Salida:
        return docker("exec", self.contenedor, "timeout", "20", *orden, espera=40)

    def estado(self) -> tuple[str, int | None, bool]:
        """El tipo que dice iw, el canal (si tiene) y si está encendida."""
        tipo, canal = "", None
        for linea in self.ejecutar("iw", "dev", self.nombre, "info").salida.splitlines():
            palabras = linea.split()
            if palabras[:1] == ["type"]:
                tipo = palabras[1]
            elif palabras[:1] == ["channel"]:
                canal = int(palabras[1])
        enlace = self.ejecutar("ip", "link", "show", self.nombre).salida
        return tipo, canal, "UP" in enlace.partition("<")[2].partition(">")[0].split(",")


@contextmanager
def tarjeta(nombre: str, guion: str) -> Iterator[Tarjeta]:
    """Una tarjeta con ese nombre, en un contenedor sin red que tiene el guion en /tmp/modo_tarjeta.sh."""
    exigir_docker()
    r = docker("build", "-q", "--label", MARCA, str(p.plantilla("u1-e1") / "laboratorio"), espera=600)
    if r.codigo:
        raise Fallo(f"no se puede construir el laboratorio de comprobación ({r.motivo}); avisa al docente")
    imagen = r.salida.strip().splitlines()[-1]
    r = docker("run", "--rm", "--label", MARCA, "--privileged", "--network", "none", "-v", "/lib/modules:/lib/modules:ro",
               imagen, "python3", "/laboratorio/radio.py")
    if r.codigo:
        raise SinRadio(r.salida.strip())
    r = docker("run", "-d", "--init", *LIMITES, "--cap-add", "NET_ADMIN", "--cap-add", "NET_RAW", "--network", "none",
               "-w", "/laboratorio", "-e", f"GUION={guion}", imagen,
               "sh", "-c", 'printf %s "$GUION" > /tmp/modo_tarjeta.sh && exec python3 -c "$0" "$1"', CREAR, nombre)
    if r.codigo:
        raise Fallo(f"no arranca el laboratorio de comprobación ({r.motivo}); avisa al docente")
    contenedor = r.salida.strip()
    try:
        limite = time.monotonic() + 30
        while "lista" not in docker("logs", contenedor).salida:
            if time.monotonic() > limite:
                raise Fallo(f"no se crea la tarjeta de comprobación ({docker('logs', contenedor).motivo}); avisa al docente")
            time.sleep(0.3)
        yield Tarjeta(contenedor, nombre)
    finally:
        docker("rm", "-f", "-v", contenedor)


def probar_modos(guion: str, nombre: str, pasos: Sequence[tuple[str, int | None]]) -> Iterator[str]:
    """Pide esos modos, uno detrás de otro, a la misma tarjeta, y mira cómo queda después de cada uno."""
    with tarjeta(nombre, guion) as t:
        for modo, canal in pasos:
            argumentos = [nombre, modo] + ([str(canal)] if canal else [])
            r = t.ejecutar("bash", "/tmp/modo_tarjeta.sh", *argumentos)
            orden = f"«bash modo_tarjeta.sh {' '.join(argumentos)}»"
            if r.codigo:
                yield f"{orden} termina con error: {r.motivo}"
                continue
            tipo, puesto, encendida = t.estado()
            if tipo != TIPOS[modo]:
                yield f"después de {orden}, la tarjeta sigue en modo {tipo or 'desconocido'}"
            elif not encendida:
                yield f"después de {orden}, la tarjeta se queda apagada"
            elif canal and puesto != canal:
                yield f"después de {orden}, la tarjeta está en el canal {puesto or 'de siempre'}"
