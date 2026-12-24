"""El código del alumno, siempre dentro de un contenedor con límites: ni red de más, ni privilegios, ni prisa infinita.

Todo lo que se crea lleva la etiqueta ra1-comprobar, de modo que limpiar() no toca nada que no sea de aquí.
"""

from __future__ import annotations

import http.client
import json
import os
import re
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Mapping

from .base import Fallo

MARCA = "ra1-comprobar"
PYTHON = "python:3.12-alpine"
IMAGENES = (PYTHON, "python:3.11-alpine")
LIMITES = ("--label", MARCA, "--memory", "256m", "--pids-limit", "128", "--cap-drop", "ALL",
           "--security-opt", "no-new-privileges")
CUERPO_MAXIMO = 5_000_000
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


def docker(*args: str, cwd: Path | None = None, espera: int = 300) -> Salida:
    try:
        r = subprocess.run(["docker", *args], cwd=cwd, env=ENTORNO, capture_output=True, text=True, timeout=espera,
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


@contextmanager
def carpeta_con(ficheros: Mapping[str, str]) -> Iterator[Path]:
    """Una carpeta temporal con esos ficheros, que cualquier usuario del contenedor puede leer."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        raiz = Path(tmp)
        raiz.chmod(0o755)
        for nombre, texto in ficheros.items():
            (raiz / nombre).parent.mkdir(parents=True, exist_ok=True)
            (raiz / nombre).write_text(texto, encoding="utf-8", newline="\n")
        yield raiz


# --- Programas de línea de órdenes ---------------------------------------------------------------

def programa(guion: Path, ficheros: Mapping[str, str], segundos: int = 30) -> object:
    """Lo que escribe en JSON el guion de Python del alumno, con esos ficheros como argumentos y sin red."""
    with carpeta_con({guion.name: guion.read_text(encoding="utf-8-sig"), **{f"datos/{n}": t for n, t in ficheros.items()}}) as raiz:
        nombre = f"{MARCA}-{raiz.name.lower()}"
        r = docker("run", "--rm", "--name", nombre, *LIMITES, "--network", "none", "--read-only", "-v", f"{raiz}:/e:ro",
                   "-w", "/e", "-e", "PYTHONDONTWRITEBYTECODE=1", "-e", "PYTHONIOENCODING=utf-8", PYTHON,
                   "python", guion.name, *(f"datos/{n}" for n in ficheros), espera=segundos)
        if r.codigo == 124:
            docker("rm", "-f", nombre)
            raise Fallo(f"{guion.name} lleva más de {segundos} segundos sin terminar")
    if r.codigo:
        raise Fallo(f"{guion.name} termina con error: {r.motivo}")
    try:
        return json.loads(r.salida)
    except json.JSONDecodeError:
        raise Fallo(f"{guion.name} tiene que escribir solo JSON; su salida empieza por «{r.salida.strip()[:60]}»")


# --- Servicios HTTP ------------------------------------------------------------------------------

@dataclass(frozen=True)
class Respuesta:
    codigo: int  # 0 si no contesta
    datos: bytes

    @property
    def texto(self) -> str:
        return self.datos.decode("utf-8", "replace")

    @property
    def json(self) -> object:
        try:
            return json.loads(self.datos)
        except ValueError:
            return None


class _SinSaltos(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_):  # una redirección no puede llevar al corrector a otra dirección
        return None


class Servicio:
    def __init__(self, base: str):
        self.base = base
        self._abrir = urllib.request.build_opener(urllib.request.ProxyHandler({}), _SinSaltos).open

    def pedir(self, metodo: str, ruta: str, cuerpo: object = None, cabeceras: Mapping[str, str] | None = None,
              segundos: int = 10) -> Respuesta:
        datos = cuerpo if isinstance(cuerpo, bytes) or cuerpo is None else json.dumps(cuerpo).encode()
        cabeceras = {"Content-Type": "application/json", **(cabeceras or {})}
        try:
            peticion = urllib.request.Request(self.base + ruta, data=datos, method=metodo, headers=cabeceras)
            with self._abrir(peticion, timeout=segundos) as r:
                return Respuesta(r.status, r.read(CUERPO_MAXIMO))
        except urllib.error.HTTPError as e:
            return Respuesta(e.code, e.read(CUERPO_MAXIMO))
        except (OSError, ValueError, http.client.HTTPException):
            return Respuesta(0, b"")


def construir(contexto: Path, que: str) -> str:
    """La imagen de esa carpeta; su nombre es su propio identificador, para que dos entregas no se mezclen."""
    if not (contexto / "Dockerfile").is_file():
        raise Fallo(f"falta {que}/Dockerfile")
    r = docker("build", "-q", "--label", MARCA, str(contexto), espera=600)
    if r.codigo:
        raise Fallo(f"docker build de {que}/ falla: {r.motivo}")
    return r.salida.strip().splitlines()[-1]


@contextmanager
def servicio(imagen: str, que: str, ficheros: Mapping[str, str] | None = None) -> Iterator[Servicio]:
    """La API de esa imagen en marcha, con los ficheros montados en /datos, hasta que se sale del bloque."""
    with carpeta_con(ficheros or {}) as datos:
        r = docker("run", "-d", *LIMITES, "-p", "127.0.0.1::8000", "-v", f"{datos}:/datos:ro", imagen)
        if r.codigo:
            raise Fallo(f"no arranca el contenedor de {que}/: {r.motivo}")
        ident = r.salida.strip()
        try:
            puerto = re.search(r":(\d+)\s*$", docker("port", ident, "8000/tcp").salida.strip())
            s = Servicio(f"http://127.0.0.1:{puerto.group(1)}") if puerto else None
            limite = time.monotonic() + 40
            while s is None or s.pedir("GET", "/salud", segundos=3).codigo != 200:
                parado = docker("inspect", "-f", "{{.State.Running}}", ident).salida.strip() != "true"
                if parado or s is None or time.monotonic() > limite:
                    raise Fallo(f"la API de {que}/ no contesta 200 en /salud por el puerto 8000: {docker('logs', '--tail', '5', ident).motivo}")
                time.sleep(0.5)
            yield s
        finally:
            docker("rm", "-f", "-v", ident)
