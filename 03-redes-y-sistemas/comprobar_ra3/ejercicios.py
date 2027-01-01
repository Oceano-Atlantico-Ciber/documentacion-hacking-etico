"""Comprobaciones públicas de cada ejercicio del RA3, en el orden de «El corrector marca fallo si» de cada enunciado.

Cada una recibe el caso (una copia del repositorio del alumno) y produce sus fallos uno a uno; lanza Fallo
cuando lo entregado no permite seguir. Lo esperado sale del laboratorio de cada alumno en preparar.py.
"""

from __future__ import annotations

import json
import sys
from typing import Callable, Iterator

import preparar as p

from .auditoria import arreglo_mal as oficinas_mal
from .base import Caso, Fallo
from .captura import buscador_mal
from .escalada import arreglar_mal, escalar_mal
from .explotacion import arreglo_mal, explotar_mal
from .intermediario import ataque_mal, defensa_mal
from .inventario import inventario_mal
from .montaje import azar
from .servidor import revisar

sys.path.insert(0, str(p.LABORATORIO / "fuentes"))
import correo  # noqa: E402  (el mismo simulador que usa el alumno en su laboratorio)

Comprobacion = Callable[[Caso], Iterator[str]]


def _json(c: Caso, nombre: str) -> dict:
    try:
        datos = json.loads(c.leer(nombre))
    except json.JSONDecodeError as e:
        raise Fallo(f"{nombre} no es JSON válido (línea {e.lineno}): {e.msg}. Revisa las comas y las comillas")
    if not isinstance(datos, dict):
        raise Fallo(f"{nombre} tiene que ser un objeto JSON, como la plantilla")
    return datos


def _texto(valor: object) -> str:
    return valor.strip() if isinstance(valor, str) else ""


def _dominio(valor: object) -> str:
    return _texto(valor).lower().rstrip(".")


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


# --- U2 · Reconocimiento e ingeniería social ------------------------------------------------------

def _comparar(donde: str, que: tuple[str, str], dados: set[str], buenos: set[str], por_que: Callable[[str], str]) -> Iterator[str]:
    """Lo que falta, solo contado; lo que sobra, con su motivo."""
    if faltan := len(buenos - dados):
        yield f"{donde}: {f'falta 1 {que[0]}' if faltan == 1 else f'faltan {faltan} {que[1]}'}"
    for x in sorted(dados - buenos)[:5]:
        yield f"{donde}: sobra «{x[:80]}»: {por_que(x)}"


def u2_e1_informacion(c: Caso) -> Iterator[str]:
    fichero = "informacion_publica.json"
    datos, real = _json(c, fichero), p.u2_e1_hospital(c.usuario)
    subdominios, correos, programas = (datos.get(k) for k in ("subdominios", "correos", "programas"))
    if not all(isinstance(x, list) for x in (subdominios, correos, programas)) or any(not isinstance(x, dict) for x in subdominios + programas):
        raise Fallo(f"{fichero} no sigue la plantilla: «subdominios», «correos» y «programas» son listas")
    buenos = {s["nombre"]: s["direccion_ip"] for s in real["subdominios"]}
    dados = {_dominio(s.get("nombre")): _texto(s.get("direccion_ip")) for s in subdominios}
    dados.pop(real["dominio"], None)  # el dominio principal no es un subdominio, pero apuntarlo no es un error

    def por_que(nombre: str) -> str:
        if nombre in real["retirados"]:
            return "tuvo un certificado, pero el DNS ya no lo conoce"
        if not nombre.endswith("." + real["dominio"]):
            return "no es un subdominio del hospital"
        return "no es un nombre concreto" if nombre.startswith("*") else "no sale en ninguna fuente"
    yield from _comparar(f"{fichero}, «subdominios»", ("subdominio", "subdominios"), set(dados), set(buenos), por_que)
    for nombre in sorted(dados.keys() & buenos.keys()):
        if dados[nombre] != buenos[nombre]:
            yield f"{fichero}: la dirección IP de {nombre} no es la que da el DNS"
    yield from _comparar(f"{fichero}, «correos»", ("correo", "correos"), {_texto(x).lower() for x in correos}, set(real["correos"]),
                         lambda x: "no sale en ninguna fuente" if x.endswith("@" + real["dominio"]) else "no es una dirección del hospital")
    suyos = {x["nombre"].lower(): x for x in real["programas"]}
    tuyos = {_texto(x.get("nombre")).lower(): _texto(x.get("version")) for x in programas}
    viejo = real["programa_retirado"]["nombre"].lower()
    yield from _comparar(f"{fichero}, «programas»", ("programa", "programas"), set(tuyos), set(suyos),
                         lambda x: "el hospital ya no lo usa" if x == viejo else "no es un programa que use el hospital. Escribe solo el nombre, como sale en la página")
    for nombre in sorted(tuyos.keys() & suyos.keys()):
        if tuyos[nombre] != suyos[nombre]["version"]:
            yield f"{fichero}: la versión de {suyos[nombre]['nombre']} no es la que sale en la fuente"


def correo_mal(c: Caso, caso: dict) -> Iterator[str]:
    """Lo que pasa con cada correo del caso si el hospital publica los registros del alumno."""
    fichero = "registros_correo.json"
    datos, registros = _json(c, fichero), {}
    for clave, nombre in (("spf", caso["dominio"]), ("dmarc", f"_dmarc.{caso['dominio']}")):
        registro = datos.get(clave)
        if not isinstance(registro, dict) or not _texto(registro.get("valor")):
            raise Fallo(f"{fichero}: falta el valor de «{clave}»")
        registros[clave] = _texto(registro["valor"])
        if _dominio(registro.get("nombre")) != nombre:
            yield f"{fichero}: el registro de «{clave}» no está en el nombre que miran los servidores de correo"
    try:
        for r in correo.probar(registros, caso):
            if r["pasa"] != r["debe"]:
                yield f"{fichero}: {r['que'][0].lower() + r['que'][1:]}: acaba {r['pasa'].replace('spam', 'en spam')} y tiene que acabar {r['debe']}"
    except correo.RegistroMal as e:
        yield f"{fichero}: {e}"


def u2_e1(c: Caso) -> Iterator[str]:
    yield from u2_e1_informacion(c)
    yield from correo_mal(c, p.u2_e1_hospital(c.usuario)["correo"])


# --- U3 · Escaneo e inventario --------------------------------------------------------------------

def u3_e1(c: Caso) -> Iterator[str]:
    suyo = p._azar(c.usuario, "u3-e1")
    p.prefijo_red(suyo)  # la red de la comprobación tiene otras direcciones, y el resto igual que en el laboratorio
    yield from inventario_mal(c.leer("inventariar.py"), suyo, "inventariar.py, en una red como la tuya")


# --- U4 · Interceptar y modificar tráfico ---------------------------------------------------------

def u4_e1(c: Caso) -> Iterator[str]:
    yield from buscador_mal(c.leer("buscar_credenciales.py"), [("buscar_credenciales.py, con tu captura", p.u4_e1_trafico(p._azar(c.usuario, "u4-e1")))])


def u4_e2(c: Caso) -> Iterator[str]:
    modificar, nginx = c.leer("modificar.py"), c.leer("nginx.conf")
    yield from ataque_mal(modificar, p.u4_e2_cambios(c.usuario), "modificar.py")
    yield from defensa_mal(nginx)


# --- U5 · Explotación y escalada de privilegios ---------------------------------------------------

def u5_e1(c: Caso) -> Iterator[str]:
    explotar, dockerfile, conf = (c.leer(n) for n in ("explotar.py", "Dockerfile", "web.conf"))
    cambios = p.u5_e1_cambios(p._azar(c.usuario, "u5-e1"))
    yield from explotar_mal(explotar, cambios, "explotar.py")
    yield from arreglo_mal(dockerfile, conf, cambios)


def u5_e2(c: Caso) -> Iterator[str]:
    escalar, arreglar = c.leer("escalar.sh"), c.leer("arreglar.sh")
    # Los mismos fallos que tiene el alumno, con otra prueba que leer.
    datos = {**p.u5_e2_servidor(p._azar(c.usuario, "u5-e2")), "prueba": p._prueba(azar)}
    yield from escalar_mal(escalar, datos, "escalar.sh")
    yield from arreglar_mal(arreglar, datos, "arreglar.sh")



# --- U6 · Defensa y auditoría final ---------------------------------------------------------------

def u6_e1_hallazgos(c: Caso, red: dict) -> Iterator[str]:
    fichero = "hallazgos.json"
    datos = _json(c, fichero)
    hallazgos = datos.get("hallazgos")
    if not isinstance(hallazgos, list) or any(not isinstance(h, dict) for h in hallazgos):
        raise Fallo(f"{fichero} no sigue la plantilla: «hallazgos» es una lista")
    reales = {"web": red["fallo_web"], "archivos": "ftp-anonimo", "datos": "base-sin-proteger"}
    vistos: set[str] = set()
    for i, h in enumerate(hallazgos, 1):
        equipo, fallo = _texto(h.get("equipo")).lower(), _texto(h.get("fallo")).lower()
        donde = f"{fichero}, hallazgo {i}"
        if equipo not in reales:
            yield f"{donde}: «equipo» tiene que ser web, archivos o datos"
        elif equipo in vistos:
            yield f"{donde}: {equipo} está repetido, y cada equipo tiene un solo fallo"
        elif fallo != reales[equipo]:
            vistos.add(equipo)
            yield f"{donde}: {equipo} no tiene el fallo «{fallo[:40]}»"
        else:
            vistos.add(equipo)
            if _texto(h.get("prueba")) != red["pruebas"][equipo]:
                yield f"{donde}: la prueba no es el texto que se ve al usar el fallo de {equipo}"
            if _texto(h.get("gravedad")).lower() != red["gravedad"][equipo]:
                yield f"{donde}: la gravedad no corresponde a los datos que deja ver {equipo}. Mira la regla en LEEME.md"
    if faltan := len(reales.keys() - vistos):
        yield f"{fichero}: {'falta el fallo de 1 equipo' if faltan == 1 else f'faltan los fallos de {faltan} equipos'}"
    if _texto(datos.get("ip_intruso")) != red["intruso"]:
        yield f"{fichero}: «ip_intruso» no es la dirección que usó el fallo de la web sin permiso. Búscala en su registro"


def u6_e1(c: Caso) -> Iterator[str]:
    suyo = p._azar(c.usuario, "u6-e1")
    red = p.u6_e1_red(suyo, p.prefijo_red(suyo))
    arreglar = c.leer("arreglar.sh")
    yield from u6_e1_hallazgos(c, red)
    yield from oficinas_mal(arreglar, red, "arreglar.sh")


COMPROBACIONES: dict[str, Comprobacion] = {"u1-e1": u1_e1, "u2-e1": u2_e1, "u3-e1": u3_e1, "u4-e1": u4_e1, "u4-e2": u4_e2, "u5-e1": u5_e1, "u5-e2": u5_e2, "u6-e1": u6_e1}
