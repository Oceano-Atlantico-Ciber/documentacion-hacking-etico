"""Un servidor del laboratorio en marcha, para probar el guion del alumno.

La imagen es siempre la del curso, nunca la que haya en el repositorio del alumno.
"""

from __future__ import annotations

import random
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

import preparar as p

from .base import Fallo
from .contenedores import LIMITES, MARCA, Salida, docker, exigir_docker

azar = random.SystemRandom()


def imagen_servidor() -> str:
    exigir_docker()
    r = docker("build", "-q", "--label", MARCA, str(p.LABORATORIO / "servidor"), espera=600)
    if r.codigo:
        raise Fallo(f"no se puede construir el servidor de comprobación ({r.motivo}); avisa al docente")
    return r.salida.strip().splitlines()[-1]


def _red() -> tuple[str, str]:
    """Una red interna con direcciones al azar y la dirección que tendrá el servidor."""
    for _ in range(10):
        prefijo = f"10.{azar.randrange(60, 250)}.{azar.randrange(1, 250)}"
        r = docker("network", "create", "--internal", "--label", MARCA, "--subnet", f"{prefijo}.0/24", f"{MARCA}-{azar.randrange(10**9)}")
        if r.codigo == 0:
            return r.salida.strip(), f"{prefijo}.{azar.randrange(10, 250)}"
    raise Fallo(f"no se puede crear la red de comprobación ({r.motivo}); avisa al docente")


@contextmanager
def servidor(datos: dict) -> Iterator[tuple[str, str]]:
    """El identificador del contenedor y su dirección IP."""
    imagen = imagen_servidor()
    red, ip = _red()
    contenedor = ""
    try:
        # CHOWN es para que el servidor reparta sus ficheros entre varios dueños; el guion se ejecuta sin ningún permiso.
        r = docker("create", "--init", *LIMITES, "--cap-add", "CHOWN", "--network", red, "--ip", ip, "--hostname", datos["nombre"], imagen)
        if r.codigo:
            raise Fallo(f"no se crea el servidor de comprobación ({r.motivo}); avisa al docente")
        contenedor = r.salida.strip()
        with tempfile.TemporaryDirectory() as tmp:
            fichero = Path(tmp) / "servidor.dat"
            fichero.write_text(p.codificar(datos), encoding="utf-8")
            fichero.chmod(0o644)
            docker("cp", str(fichero), f"{contenedor}:/laboratorio/servidor.dat")
        docker("start", contenedor)
        limite = time.monotonic() + 30
        while "en marcha" not in docker("logs", contenedor).salida:
            if time.monotonic() > limite:
                raise Fallo(f"no arranca el servidor de comprobación ({docker('logs', contenedor).motivo}); avisa al docente")
            time.sleep(0.3)
        yield contenedor, ip
    finally:
        if contenedor:
            docker("rm", "-f", "-v", contenedor)
        docker("network", "rm", red)


def revisar(guion: str, datos: dict) -> tuple[Salida, str]:
    """Lo que escribe el guion, ejecutado con la cuenta auditor, y la dirección IP del servidor."""
    with servidor(datos) as (contenedor, ip):
        docker("exec", "-i", "-u", "auditor", contenedor, "sh", "-c", "cat > /tmp/revisar_servidor.sh", entrada=guion)
        return docker("exec", "-u", "auditor", "-w", "/tmp", contenedor, "timeout", "20", "bash", "revisar_servidor.sh", espera=40), ip
