"""Comprobaciones públicas de cada ejercicio del RA2, en el orden de «El corrector marca fallo si» de cada enunciado.

Cada una recibe el caso (una copia del repositorio del alumno) y produce sus fallos uno a uno; lanza Fallo
cuando lo entregado no permite seguir. Lo esperado sale de las redes de cada alumno en preparar.py.
"""

from __future__ import annotations

import json
from typing import Callable, Iterator

import preparar as p

from .base import Caso, Fallo
from .wifi import probar_modos

Comprobacion = Callable[[Caso], Iterator[str]]


def _json(c: Caso, nombre: str) -> dict:
    try:
        datos = json.loads(c.leer(nombre))
    except json.JSONDecodeError as e:
        raise Fallo(f"{nombre} no es JSON válido (línea {e.lineno}): {e.msg}")
    if not isinstance(datos, dict):
        raise Fallo(f"{nombre} tiene que ser un objeto JSON, como la plantilla")
    return datos


def _mac(valor: object) -> str:
    return valor.strip().lower().replace("-", ":") if isinstance(valor, str) else ""


# --- U1 · Cómo funciona una Wi-Fi -----------------------------------------------------------------

def u1_e1_inventario(c: Caso) -> Iterator[str]:
    apuntadas = _json(c, "inventario.json").get("redes")
    if not isinstance(apuntadas, list) or not all(isinstance(r, dict) for r in apuntadas):
        raise Fallo("inventario.json: «redes» tiene que ser una lista de redes, como en la plantilla")
    reales = {r["bssid"]: r for r in p.u1_e1_redes(c.usuario)}
    vistas = [_mac(r.get("bssid")) for r in apuntadas]
    for bssid in sorted({b for b in vistas if vistas.count(b) > 1 and b in reales}):
        yield f"inventario.json: el BSSID {bssid} está en más de una red"
    if faltan := len(set(reales) - set(vistas)):
        yield f"inventario.json: {'falta 1 red' if faltan == 1 else f'faltan {faltan} redes'} de las que se oyen en tu laboratorio"
    for r, bssid in zip(apuntadas, vistas):
        nombre = r.get("nombre")
        que = f"inventario.json, red «{nombre}»"
        if bssid not in reales:
            yield f"{que}: ningún punto de acceso de tu laboratorio tiene el BSSID «{r.get('bssid', '')}»"
            continue
        real = reales[bssid]
        if nombre != real["nombre"]:
            yield f"{que}: el punto de acceso {bssid} anuncia otro nombre"
        if r.get("canal") != real["canal"] or isinstance(r.get("canal"), bool):
            yield f"{que}: «canal» no es el número del canal en el que emite"
        if r.get("en_alcance") is not real["en_alcance"]:
            yield f"{que}: «en_alcance» no coincide con lo que autoriza el hospital en LEEME.md"
        clientes = r.get("macs_clientes")
        if not isinstance(clientes, list):
            yield f"{que}: «macs_clientes» tiene que ser una lista, vacía si no hay ninguno"
        elif not real["en_alcance"]:
            if clientes:
                yield f"{que}: está fuera de tu alcance, así que «macs_clientes» va vacía"
        else:
            tuyas, suyas = {_mac(m) for m in clientes}, set(real["macs_clientes"])
            if suyas - tuyas:
                yield f"{que}: falta algún cliente conectado"
            if tuyas - suyas:
                yield f"{que}: hay alguna MAC que no es de un cliente conectado a esta red"


def u1_e1(c: Caso) -> Iterator[str]:
    yield from u1_e1_inventario(c)
    yield from probar_modos(c.leer("modo_tarjeta.sh"), "wlan0",
                            [("monitor", 6), ("adhoc", None), ("infraestructura", None), ("monitor", 11)])


COMPROBACIONES: dict[str, Comprobacion] = {"u1-e1": u1_e1}
