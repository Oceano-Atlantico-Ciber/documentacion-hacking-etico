"""Comprobaciones públicas de cada ejercicio del RA3, en el orden de «El corrector marca fallo si» de cada enunciado.

Cada una recibe el caso (una copia del repositorio del alumno) y produce sus fallos uno a uno; lanza Fallo
cuando lo entregado no permite seguir. Lo esperado sale del laboratorio de cada alumno en preparar.py.
"""

from __future__ import annotations

from typing import Callable, Iterator

import preparar as p

from .base import Caso, Fallo
from .servidor import revisar

Comprobacion = Callable[[Caso], Iterator[str]]


# --- U1 · Linux y redes ---------------------------------------------------------------------------

def u1_e1_esperado(datos: dict, ip: str) -> dict[str, set[str]]:
    return {
        "direccion_ip": {ip},
        "puerto_en_red": {str(x["puerto"]) for x in datos["puertos"] if x["direccion"] == "0.0.0.0"},
        "usuario_con_terminal": {"root", "auditor"} | {u["nombre"] for u in datos["usuarios"] if u["programa"] not in p.SIN_TERMINAL},
        "fichero_modificable": {f["ruta"] for f in datos["ficheros"] if f["tipo"] == "fichero" and f["permisos"] in p.ABIERTOS},
    }


PISTAS = {
    "puerto_en_red": ". Mira en Linux 3 desde dónde se puede usar cada puerto",
    "usuario_con_terminal": ". Mira en Linux 2 qué programas abren una terminal",
    "fichero_modificable": ". Mira en Linux 1 cómo se busca por un solo permiso",
}


def _por_que_sobra(clave: str, valor: str, datos: dict) -> str:
    if clave == "puerto_en_red" and valor in {str(x["puerto"]) for x in datos["puertos"]}:
        return "solo atiende al propio servidor"
    if clave == "usuario_con_terminal" and valor in {u["nombre"] for u in datos["usuarios"]}:
        return "esa cuenta no puede abrir una terminal"
    if clave == "fichero_modificable":
        for f in datos["ficheros"]:
            if f["ruta"] == valor:
                return "es una carpeta" if f["tipo"] == "carpeta" else "no lo puede cambiar cualquiera"
        return "no es un fichero que pueda cambiar cualquiera"
    return "no es un dato de los que se piden"


def revision_mal(guion: str, datos: dict, donde: str) -> Iterator[str]:
    """Ejecuta el guion en ese servidor y compara lo que escribe con lo que hay, sin mirar el orden."""
    r, ip = revisar(guion, datos)
    if r.codigo == 124:
        raise Fallo(f"{donde}: tarda más de 20 segundos")
    esperado = u1_e1_esperado(datos, ip)
    dado: dict[str, set[str]] = {clave: set() for clave in esperado}
    fallos, raras = [], []
    for linea in r.salida.splitlines():
        clave, _, valor = linea.strip().partition(" ")
        if clave in dado:
            dado[clave].add(valor.strip())
        elif clave:
            raras.append(linea.strip()[:80])
    if raras:
        otras = f" (y {len(raras) - 1} más)" if len(raras) > 1 else ""
        fallos.append(f"{donde}: la línea «{raras[0]}»{otras} no empieza por ninguna de las cuatro palabras")
    for clave, buenos in esperado.items():
        if not dado[clave]:
            fallos.append(f"{donde}: no escribe ninguna línea {clave}")
        elif faltan := len(buenos - dado[clave]):
            fallos.append(f"{donde}: {'falta 1 línea' if faltan == 1 else f'faltan {faltan} líneas'} {clave}{PISTAS.get(clave, '')}")
        del_hospital = {f["ruta"] for f in datos["ficheros"]}
        sobran = sorted(dado[clave] - buenos, key=lambda v: (v not in del_hospital, v))  # primero, lo que se reconoce
        fallos += [f"{donde}: sobra «{clave} {valor[:80]}»: {_por_que_sobra(clave, valor, datos)}" for valor in sobran[:3]]
        if len(sobran) > 3:
            fallos.append(f"{donde}: sobran {len(sobran) - 3} líneas más {clave}")
    if fallos and r.error.strip():
        yield f"{donde}: Linux avisa de un error: {r.motivo}"
    yield from fallos


def u1_e1(c: Caso) -> Iterator[str]:
    yield from revision_mal(c.leer("revisar_servidor.sh"), p.u1_e1_servidor(p._azar(c.usuario, "u1-e1")), "revisar_servidor.sh, en tu servidor")


COMPROBACIONES: dict[str, Comprobacion] = {"u1-e1": u1_e1}
