#!/usr/bin/env python3
"""Deja los ficheros de partida de un ejercicio del RA3 en tu repositorio de entregas.

Uso, desde cualquier carpeta de tu repositorio:

    py ../documentacion-hacking-etico/03-redes-y-sistemas/preparar.py u1-e1     (Windows; en Linux o macOS, python3)

Escribe en ra3/<ejercicio>/ y no hace commits. Cada alumno tiene su propio laboratorio, generado a partir de su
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
RAIZ = "ra3"
UNIDADES = {"u1": "01-linux-y-redes"}
EJERCICIOS = ("u1-e1",)
LABORATORIO = AQUI / "laboratorio"  # los equipos del hospital, uno por carpeta


def etiqueta(ejercicio: str) -> str:
    return f"entrega-ra3-{ejercicio}"


def plantilla(ejercicio: str) -> Path:
    unidad, ej = ejercicio.split("-")
    return AQUI / UNIDADES[unidad] / "ejercicios" / "plantillas" / ej


def _azar(usuario: str, ejercicio: str) -> random.Random:
    resumen = hashlib.sha256(f"{usuario.lower()}:ra3-{ejercicio}".encode()).digest()
    return random.Random(int.from_bytes(resumen[:8], "big"))


def _leer(ejercicio: str, nombre: str) -> str:
    return (plantilla(ejercicio) / nombre).read_text(encoding="utf-8")


def _copiar(ejercicio: str, *nombres: str) -> dict[str, str]:
    return {n: _leer(ejercicio, n) for n in nombres}


def _equipo(nombre: str, datos: dict) -> dict[str, str]:
    """Los ficheros con los que Docker construye un equipo del laboratorio, y los datos de este alumno."""
    return {**{f"laboratorio/{f.name}": f.read_text(encoding="utf-8") for f in sorted((LABORATORIO / nombre).iterdir()) if f.is_file()},
            f"laboratorio/{nombre}.dat": codificar(datos)}


def codificar(datos: dict) -> str:
    return base64.b64encode(json.dumps(datos).encode()).decode() + "\n"


# --- U1 · Linux y redes ---------------------------------------------------------------------------

SERVIDORES = ("citas", "farmacia", "archivo", "laboratorio", "nominas", "radiologia")
PERSONAS = ("ana", "bruno", "carla", "diego", "elena", "fatima", "hugo", "irene", "jorge", "lucia", "marcos", "nuria")
SERVICIOS = ("copias", "impresion", "informes", "correo", "avisos", "inventario")
PUERTOS = (21, 22, 25, 80, 443, 3306, 5000, 5432, 6379, 8000, 8080, 8443, 9000, 9090)
PUERTOS_127 = (1127, 8127, 9127)  # en la red, para que buscar «127» en toda la línea no valga
SIN_TERMINAL = ("/usr/sbin/nologin", "/bin/false")
FICHEROS = ("/etc/hospital/conexion.conf", "/etc/hospital/avisos.conf", "/etc/copias/destino.conf", "/opt/copias/copiar.sh",
            "/opt/citas/arrancar.sh", "/opt/citas/version.txt", "/srv/turnos/enero.csv", "/srv/turnos/febrero.csv",
            "/srv/informes/resumen.txt", "/srv/informes/pacientes.csv", "/srv/web/index.html", "/srv/web/estilo.css")
CARPETAS = ("/srv/intercambio", "/opt/temporal", "/srv/subidas")
ABIERTOS, CERRADOS = ("666", "646", "777"), ("644", "664", "755", "775", "774")


def u1_e1_servidor(azar: random.Random) -> dict:
    """Un servidor con cosas que hay que apuntar y otras que se les parecen: puertos que solo atienden al propio servidor,
    cuentas sin terminal, ficheros que solo cambia un grupo y una carpeta abierta a todos."""
    puertos, personas, servicios = (azar.sample(lista, len(lista)) for lista in (PUERTOS, PERSONAS, SERVICIOS))
    en_red, internos, entran = azar.randint(2, 4), azar.randint(1, 3), azar.randint(2, 4)
    puertos.insert(0, azar.choice(PUERTOS_127))
    usuarios = [{"nombre": n, "descripcion": "Personal del hospital", "programa": azar.choice(("/bin/bash", "/bin/sh"))} for n in personas[:entran]]
    usuarios += [{"nombre": n, "descripcion": "Ya no trabaja aqui", "programa": azar.choice(SIN_TERMINAL)} for n in personas[entran:entran + azar.randint(1, 2)]]
    usuarios += [{"nombre": servicios[0], "descripcion": "Servicio, usa /bin/bash en sus guiones", "programa": SIN_TERMINAL[0]},
                 {"nombre": servicios[1], "descripcion": "Servicio", "programa": SIN_TERMINAL[1]}]
    azar.shuffle(usuarios)
    rutas = azar.sample(FICHEROS, azar.randint(7, 10))
    abiertos = azar.sample(ABIERTOS, azar.randint(2, 3))
    ficheros = [{"ruta": r, "tipo": "fichero", "permisos": abiertos[i] if i < len(abiertos) else azar.choice(CERRADOS)} for i, r in enumerate(rutas)]
    ficheros.append({"ruta": azar.choice(CARPETAS), "tipo": "carpeta", "permisos": "777"})
    azar.shuffle(ficheros)
    return {"nombre": f"servidor-{azar.choice(SERVIDORES)}", "usuarios": usuarios, "ficheros": ficheros,
            "puertos": [{"direccion": "0.0.0.0" if i < en_red else "127.0.0.1", "puerto": n} for i, n in enumerate(puertos[:en_red + internos])]}


def u1_e1(usuario: str) -> Mapping[str, str]:
    servidor = u1_e1_servidor(_azar(usuario, "u1-e1"))
    return {
        **_copiar("u1-e1", ".gitattributes", "revisar_servidor.sh"),
        **{n: _leer("u1-e1", n).format(nombre=servidor["nombre"]) for n in ("LEEME.md", "docker-compose.yml")},
        **_equipo("servidor", servidor),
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
