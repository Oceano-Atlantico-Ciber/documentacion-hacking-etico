"""Docker, para ejecutar el código del alumno con límites.

Todo lo que se crea lleva la etiqueta ra2-comprobar, de modo que limpiar() no toca nada que no sea de aquí.
"""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .base import Fallo

MARCA = "ra2-comprobar"
LIMITES = ("--label", MARCA, "--memory", "256m", "--pids-limit", "128", "--cap-drop", "ALL",
           "--security-opt", "no-new-privileges")
# Ninguna variable de quien corrige llega a Docker; en Windows, docker necesita estas para encontrarse a sí mismo.
ENTORNO = {k: os.environ[k] for k in ("PATH", "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "PROGRAMDATA",
                                      "PROGRAMFILES", "PROGRAMW6432", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR",
                                      "TEMP", "TMP") if k in os.environ}


@dataclass(frozen=True)
class Salida:
    codigo: int
    salida: str
    error: str

    @property
    def motivo(self) -> str:
        """La última línea de error, que es la que suele explicar el fallo."""
        lineas = [l.strip() for l in (self.error or self.salida).splitlines() if l.strip()]
        return lineas[-1][-300:] if lineas else f"código {self.codigo}"


def docker(*args: str, cwd: Path | None = None, espera: int = 300, entrada: str | None = None) -> Salida:
    try:
        r = subprocess.run(["docker", *args], cwd=cwd, env=ENTORNO, input=entrada, capture_output=True, text=True, timeout=espera,
                           encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return Salida(124, "", f"más de {espera} s sin terminar")
    return Salida(r.returncode, r.stdout, r.stderr)


def exigir_docker() -> None:
    try:
        if docker("info", espera=60).codigo == 0:
            return
    except FileNotFoundError:
        pass
    raise Fallo("Docker no responde: arranca Docker Desktop y vuelve a probar")


def limpiar() -> None:
    if ids := docker("ps", "-aq", "--filter", f"label={MARCA}").salida.split():
        docker("rm", "-f", "-v", *ids)
    if ids := docker("images", "-q", "--filter", f"label={MARCA}").salida.split():
        docker("rmi", "-f", *set(ids))
