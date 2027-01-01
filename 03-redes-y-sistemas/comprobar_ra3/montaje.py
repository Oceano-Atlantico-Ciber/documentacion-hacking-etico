"""Redes y equipos del laboratorio para una comprobación, que se quitan solos al terminar.

Las imágenes son siempre las del curso, nunca las que haya en el repositorio del alumno.
"""

from __future__ import annotations

import random
import tempfile
import time
from pathlib import Path

import preparar as p

from .base import Fallo
from .contenedores import LIMITES, MARCA, Salida, docker, exigir_docker

azar = random.SystemRandom()


class Montaje:
    def __init__(self) -> None:
        exigir_docker()
        self._contenedores: list[str] = []
        self._redes: list[str] = []

    def __enter__(self) -> Montaje:
        return self

    def __exit__(self, *_: object) -> None:
        if self._contenedores:
            docker("rm", "-f", "-v", *self._contenedores)
        if self._redes:
            docker("network", "rm", *self._redes)

    def imagen(self, equipo: str) -> str:
        r = docker("build", "-q", "--label", MARCA, str(p.LABORATORIO / equipo), espera=600)
        if r.codigo:
            raise Fallo(f"no se puede construir el equipo «{equipo}» ({r.motivo}); avisa al docente")
        return r.salida.strip().splitlines()[-1]

    def red(self) -> tuple[str, str]:
        """Una red interna con direcciones al azar: su identificador y los tres primeros números."""
        for _ in range(10):
            prefijo = p.prefijo_red(azar)
            r = docker("network", "create", "--internal", "--label", MARCA, "--subnet", f"{prefijo}.0/24", "--gateway", f"{prefijo}.254",
                       f"{MARCA}-{azar.randrange(10**9)}")
            if r.codigo == 0:
                self._redes.append(r.salida.strip())
                return r.salida.strip(), prefijo
        raise Fallo(f"no se puede crear la red de comprobación ({r.motivo}); avisa al docente")

    def equipo(self, equipo: str, red: str, ip: str = "", *opciones: str, permisos: tuple[str, ...] = (), limites: tuple[str, ...] = LIMITES, datos: dict | None = None,
               antes: dict[str, str] | None = None, listo: str = "") -> str:
        """Arranca un equipo, con los ficheros de «antes» ya puestos, y espera a que escriba el texto de «listo». Devuelve su identificador."""
        return self.contenedor(self.imagen(equipo), red, ip, *opciones, permisos=permisos, limites=limites, listo=listo, nombre=equipo,
                               antes={**({f"/laboratorio/{equipo}.dat": p.codificar(datos)} if datos is not None else {}), **(antes or {})})

    def contenedor(self, imagen: str, red: str, ip: str = "", *opciones: str, permisos: tuple[str, ...] = (), antes: dict[str, str] | None = None,
                   listo: str = "", nombre: str = "web", limites: tuple[str, ...] = LIMITES) -> str:
        """Lo mismo, con una imagen ya construida."""
        r = docker("create", "--init", *limites, *(x for c in permisos for x in ("--cap-add", c)), "--network", red, *(("--ip", ip) if ip else ()), *opciones, imagen)
        if r.codigo:
            raise Fallo(f"no se crea el equipo «{nombre}» ({r.motivo}); avisa al docente")
        contenedor = r.salida.strip()
        self._contenedores.append(contenedor)
        for ruta, texto in (antes or {}).items():
            self.copiar(contenedor, ruta, texto)
        r = docker("start", contenedor)
        limite = time.monotonic() + 40
        while r.codigo or listo not in docker("logs", contenedor).salida:
            if r.codigo or time.monotonic() > limite:
                raise Fallo(f"no arranca el equipo «{nombre}» ({(r if r.codigo else docker('logs', contenedor)).motivo}); avisa al docente")
            time.sleep(0.3)
        return contenedor

    @staticmethod
    def copiar(contenedor: str, ruta: str, texto: str) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fichero = Path(tmp) / "fichero"
            fichero.write_text(texto, encoding="utf-8", newline="\n")
            fichero.chmod(0o644)
            r = docker("cp", str(fichero), f"{contenedor}:{ruta}")
        if r.codigo:
            raise Fallo(f"no se puede copiar {ruta} ({r.motivo}); avisa al docente")

    @staticmethod
    def ejecutar(contenedor: str, *orden: str, segundos: int = 60, carpeta: str = "/", usuario: str = "") -> Salida:
        """Una orden dentro del equipo, con un máximo de tiempo. Código 124 si no termina."""
        return docker("exec", *(("-u", usuario) if usuario else ()), "-w", carpeta, contenedor, "timeout", str(segundos), *orden, espera=segundos + 20)
