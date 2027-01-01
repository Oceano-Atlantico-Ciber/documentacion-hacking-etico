"""Comprobaciones públicas de cada ejercicio del RA2, en el orden de «El corrector marca fallo si» de cada enunciado.

Cada una recibe el caso (una copia del repositorio del alumno) y produce sus fallos uno a uno; lanza Fallo
cuando lo entregado no permite seguir. Lo esperado sale de las redes de cada alumno en preparar.py.
"""

from __future__ import annotations

import json
import secrets
from typing import Callable, Iterator

import preparar as p

from .base import Caso, Fallo
from .wifi import probar_modos, probar_red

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


# --- U2 · Atacar y proteger una Wi-Fi -------------------------------------------------------------

VARIABLE = "${CLAVE_WIFI}"


def u2_e1_acceso(c: Caso) -> Iterator[str]:
    acceso, real = _json(c, "acceso.json"), p.u2_e1_redes(c.usuario)[0]
    if acceso.get("nombre") != real["nombre"]:
        yield "acceso.json: «nombre» no es el de la red que te autoriza a atacar LEEME.md"
    if _mac(acceso.get("bssid")) != real["bssid"]:
        yield "acceso.json: «bssid» no es el del punto de acceso de esa red"
    if acceso.get("canal") != real["canal"] or isinstance(acceso.get("canal"), bool):
        yield "acceso.json: «canal» no es el número del canal en el que emite"
    codigo = acceso.get("codigo_intranet")
    if not isinstance(codigo, str) or codigo.strip().upper() != real["intranet"]["codigo"]:
        yield "acceso.json: «codigo_intranet» no es el que enseña la intranet de tu laboratorio"


def u2_e1_hostapd(c: Caso) -> Iterator[str]:
    conf, real = c.leer("hostapd.conf"), p.u2_e1_redes(c.usuario)[0]
    opciones = [tuple(x.strip() for x in linea.split("=", 1)) for linea in conf.splitlines()
                if "=" in linea and not linea.lstrip().startswith("#")]
    claves = [v for k, v in opciones if k in ("wpa_passphrase", "sae_password", "wpa_psk")]
    if not claves or any(v != VARIABLE for v in claves):
        yield f"hostapd.conf: la contraseña no se escribe aquí; deja {VARIABLE} y ponla en .env"
        return
    r = probar_red(conf, secrets.token_hex(12))
    if not r["arranca"]:
        yield f"hostapd.conf: el punto de acceso no arranca: {' / '.join(r['error'])[:300]}"
        return
    if r["nombre"] != real["nombre"] or r["canal"] != real["canal"]:
        yield "hostapd.conf: el hospital quiere el mismo nombre de red y el mismo canal"
    if not r["wpa3"]:
        yield "hostapd.conf: un equipo con WPA3 y la contraseña correcta no consigue entrar"
    if r["wpa2"]:
        yield "hostapd.conf: todavía entran equipos con WPA2, así que se puede capturar su saludo y probar contraseñas"
    if r["wpa3_sin_pmf"]:
        yield "hostapd.conf: entra un equipo sin PMF; el punto de acceso tiene que exigirlo"
    if r.get("desconecta"):
        yield "hostapd.conf: el ataque de desconexión todavía echa a los equipos"


def u2_e1(c: Caso) -> Iterator[str]:
    yield from u2_e1_acceso(c)
    if (c.carpeta / ".env").exists():
        yield "has subido .env, con la contraseña nueva: sácalo del repositorio y cambia la contraseña"
    yield from u2_e1_hostapd(c)


COMPROBACIONES: dict[str, Comprobacion] = {"u1-e1": u1_e1, "u2-e1": u2_e1}
