#!/usr/bin/env python3
"""Deja los ficheros de partida de un ejercicio del RA2 en tu repositorio de entregas.

Uso, desde cualquier carpeta de tu repositorio:

    py ../documentacion-hacking-etico/02-redes-inalambricas/preparar.py u1-e1     (Windows; en Linux o macOS, python3)

Escribe en ra2/<ejercicio>/ y no hace commits. Cada alumno tiene sus propias redes, generadas a partir de su
usuario de GitHub, que se deduce del remoto origin (entregas-<usuario>). Este mismo módulo es el que usan el
corrector y pruebas.py para saber qué esperar, de modo que no hay que tocarlo.
"""

from __future__ import annotations

import base64
import hashlib
import json
import random
import subprocess
import sys
from pathlib import Path
from typing import Callable, Mapping

AQUI = Path(__file__).resolve().parent
RAIZ = "ra2"
UNIDADES = {"u1": "01-como-funciona-una-wifi"}
EJERCICIOS = ("u1-e1",)


def etiqueta(ejercicio: str) -> str:
    return f"entrega-ra2-{ejercicio}"


def plantilla(ejercicio: str) -> Path:
    unidad, ej = ejercicio.split("-")
    return AQUI / UNIDADES[unidad] / "ejercicios" / "plantillas" / ej


def _azar(usuario: str, ejercicio: str) -> random.Random:
    resumen = hashlib.sha256(f"{usuario.lower()}:ra2-{ejercicio}".encode()).digest()
    return random.Random(int.from_bytes(resumen[:8], "big"))


def _leer(ejercicio: str, nombre: str) -> str:
    return (plantilla(ejercicio) / nombre).read_text(encoding="utf-8")


def _copiar(ejercicio: str, *nombres: str) -> dict[str, str]:
    return {n: _leer(ejercicio, n) for n in nombres}


# --- U1 · Cómo funciona una Wi-Fi -----------------------------------------------------------------

CERRADAS = ("PERSONAL", "EQUIPOS", "URGENCIAS", "LABORATORIO", "FARMACIA", "ADMINISTRACION")
VECINOS = ("CAFETERIA-LUNA", "TALLER-RIOS", "FAMILIA-SOTO", "GIMNASIO-NORTE", "HOTEL-MIRADOR", "PISO-3B")


def u1_e1_redes(usuario: str) -> list[dict]:
    """Las redes que se oyen: dos del hospital con contraseña, la de invitados y dos de vecinos."""
    azar = _azar(usuario, "u1-e1")
    mac = lambda inicio: ":".join([inicio] + [f"{azar.randrange(256):02x}" for _ in range(5)])  # noqa: E731
    nombres = [f"HVALDESOL-{n}" for n in (*azar.sample(CERRADAS, 2), "INVITADOS")] + azar.sample(VECINOS, 2)
    clientes = azar.sample((0, 1, 2), 2) + [azar.randint(1, 2), 1, 0]
    redes = [{"nombre": n, "bssid": mac("02"), "canal": canal, "en_alcance": n.startswith("HVALDESOL-"),
              "abierta": n.endswith("INVITADOS"), "macs_clientes": [mac("06") for _ in range(cuantos)]}
             for n, canal, cuantos in zip(nombres, azar.sample(range(1, 12), 5), clientes)]
    azar.shuffle(redes)
    return redes


def u1_e1(usuario: str) -> Mapping[str, str]:
    redes = u1_e1_redes(usuario)
    nombres = "\n".join(f"- `{n}`" for n in sorted(r["nombre"] for r in redes if r["en_alcance"]))
    return {
        **_copiar("u1-e1", ".gitattributes", "docker-compose.yml", "modo_tarjeta.sh", "inventario.json",
                  "laboratorio/Dockerfile", "laboratorio/radio.py", "laboratorio/hospital.py", "laboratorio/captura.py"),
        "laboratorio/redes.dat": base64.b64encode(json.dumps(redes).encode()).decode() + "\n",
        "LEEME.md": _leer("u1-e1", "LEEME.md").format(nombres=nombres),
    }


ESCENARIOS: dict[str, Callable[[str], Mapping[str, str]]] = {"u1-e1": u1_e1}


# --- Aplicación en el repositorio del alumno ------------------------------------------------------

class Error(Exception):
    pass


def _git(*args: str, cwd: Path) -> str:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise Error(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def usuario_de(remoto: str) -> str:
    repositorio = remoto.replace("\\", "/").rstrip("/").rpartition("/")[2].removesuffix(".git")
    usuario = repositorio.removeprefix("entregas-").lower()
    if usuario == repositorio.lower() or not usuario.replace("-", "").isalnum():
        raise Error(f"el remoto origin ({remoto}) no es un repositorio entregas-<usuario>")
    return usuario


def preparar(ejercicio: str, cwd: Path) -> None:
    raiz = Path(_git("rev-parse", "--show-toplevel", cwd=cwd))
    usuario = usuario_de(_git("remote", "get-url", "origin", cwd=raiz))
    destino = raiz / RAIZ / ejercicio
    if destino.exists():
        raise Error(f"{ejercicio} ya está preparado (existe {RAIZ}/{ejercicio}/)")
    for nombre, contenido in ESCENARIOS[ejercicio](usuario).items():
        fichero = destino / nombre
        fichero.parent.mkdir(parents=True, exist_ok=True)
        fichero.write_text(contenido, encoding="utf-8", newline="\n")
    print(f"{ejercicio} preparado para {usuario} en {RAIZ}/{ejercicio}/. Sigue el enunciado.")


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in EJERCICIOS:
        print(f"uso: py preparar.py {{{','.join(EJERCICIOS)}}}", file=sys.stderr)
        return 2
    try:
        preparar(argv[0], Path.cwd())
    except Error as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
