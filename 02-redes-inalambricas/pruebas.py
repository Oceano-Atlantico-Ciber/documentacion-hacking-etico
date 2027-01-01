#!/usr/bin/env python3
"""Comprueba un ejercicio del RA2 en tu equipo con las mismas comprobaciones públicas que el corrector.

Uso, desde cualquier carpeta de tu repositorio de entregas:

    py ../documentacion-hacking-etico/02-redes-inalambricas/pruebas.py u1-e1    (Windows)
    py ../documentacion-hacking-etico/02-redes-inalambricas/pruebas.py          (todos)

Se evalúa lo mismo que evaluará el corrector: lo que hay en la etiqueta entrega-ra2-<ejercicio> si ya existe
y, si no, lo que hay en main. Lo que no tienes en un commit no cuenta. Se trabaja sobre una copia, así que tu
carpeta no cambia.

Ejecuta tu código en contenedores aparte, que quita al terminar: ten Docker Desktop en marcha.
"""

from __future__ import annotations

import io
import os
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import preparar as p  # noqa: E402
from comprobar_ra2.base import Caso, Fallo  # noqa: E402
from comprobar_ra2.contenedores import limpiar  # noqa: E402
from comprobar_ra2.ejercicios import COMPROBACIONES  # noqa: E402
from comprobar_ra2.wifi import SinRadio  # noqa: E402


def git(*args: str, cwd: Path) -> str:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def main(argv: list[str]) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    pedidos = argv or list(p.EJERCICIOS)
    if any(e not in p.EJERCICIOS for e in pedidos):
        print(f"uso: py pruebas.py [{' '.join(p.EJERCICIOS)}]", file=sys.stderr)
        return 2
    try:
        raiz = Path(git("rev-parse", "--show-toplevel", cwd=Path.cwd()))
        usuario = p.usuario_de(git("remote", "get-url", "origin", cwd=raiz))
    except Exception as e:
        print(f"Ejecútalo desde tu repositorio entregas-<usuario>: {e}", file=sys.stderr)
        return 2
    mal = 0
    for ej in pedidos:
        etiqueta = p.etiqueta(ej)
        ref, que = (etiqueta, f"etiqueta {etiqueta}") if git("tag", "-l", etiqueta, cwd=raiz) else ("main", "main, todavía sin etiqueta")
        archivo = subprocess.run(["git", "archive", "--format=tar", ref, f"{p.RAIZ}/{ej}"], cwd=raiz, capture_output=True)
        if archivo.returncode:
            print(f"{ej.upper()} · sin empezar: {ref} no tiene {p.RAIZ}/{ej}/. Si ya lo has hecho, guárdalo en un commit")
            continue
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            copia = Path(tmp) / "repo"
            tarfile.open(fileobj=io.BytesIO(archivo.stdout)).extractall(copia, filter="data")
            # git archive pone a cada fichero la hora de su commit; con dos ejercicios subidos en el mismo segundo,
            # Docker puede reaprovechar el contexto del anterior y construir código viejo. Se les pone la hora de ahora.
            for f in Path(copia).rglob("*"):
                if not f.is_symlink():
                    os.utime(f)
            print(f"{ej.upper()} · {que} · comprobando…", flush=True)
            if ref == etiqueta and git("diff", "--name-only", etiqueta, "main", "--", f"{p.RAIZ}/{ej}", cwd=raiz):
                print("  ! main tiene cambios que la etiqueta no incluye: para que cuenten, mueve la etiqueta")
            if git("status", "--porcelain", "--", f"{p.RAIZ}/{ej}", cwd=raiz):
                print("  ! tienes cambios sin guardar en un commit: no se comprueban")
            fallos: list[str] = []
            try:
                fallos.extend(COMPROBACIONES[ej](Caso(usuario, copia, ej)))
            except Fallo as e:
                fallos.append(str(e))
            except SinRadio:
                print("  ! este equipo no puede simular la Wi-Fi: lo que usa la tarjeta lo probará el corrector")
            except Exception as e:  # un fallo de las pruebas no es un fallo tuyo
                fallos.append(f"las pruebas no han podido terminar ({e}); avisa al docente")
        if fallos:
            mal += 1
            for f in fallos:
                print(f"  ✗ {f}")
        else:
            print("  ✓ pasa las pruebas públicas; falta lo que solo mira el corrector")
    try:
        limpiar()
    except FileNotFoundError:  # sin Docker no hay nada que quitar
        pass
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
