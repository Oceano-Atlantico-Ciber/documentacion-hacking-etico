"""Comprobaciones públicas de cada ejercicio del RA2, en el orden de «El corrector marca fallo si» de cada enunciado.

Cada una recibe el caso (una copia del repositorio del alumno) y produce sus fallos uno a uno; lanza Fallo
cuando lo entregado no permite seguir. Lo esperado sale de las redes de cada alumno en preparar.py.
"""

from __future__ import annotations

import json
import re
import secrets
from typing import Callable, Iterator

import preparar as p

from .base import Caso, Fallo
from .contenedores import LIMITES, docker
from .wifi import imagen_laboratorio, probar_modos, probar_red

Comprobacion = Callable[[Caso], Iterator[str]]


def _json(c: Caso, nombre: str) -> dict:
    try:
        datos = json.loads(c.leer(nombre))
    except json.JSONDecodeError as e:
        raise Fallo(f"{nombre} no es JSON válido (línea {e.lineno}): {e.msg}. Revisa las comas y las comillas, y que cada texto vaya en una sola línea")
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


# --- U3 · Detectar ataques ------------------------------------------------------------------------

ALERTAS = {"desconexion_masiva": ("bssid", "segundo"), "punto_acceso_falso": ("nombre", "bssid", "canal")}


def alertas_mal(obtenido: object, tramas: list[dict], autorizados: list[dict], donde: str) -> Iterator[str]:
    """Compara unas alertas con las que tienen que salir de esas tramas, sin mirar el orden."""
    lista = obtenido.get("alertas") if isinstance(obtenido, dict) else None
    if not isinstance(lista, list) or any(not isinstance(a, dict) or a.get("tipo") not in ALERTAS for a in lista):
        yield f"{donde}: tiene que ser {{\"alertas\": [...]}}, y cada alerta, de uno de los dos tipos de la plantilla"
        return
    clave = lambda a: tuple(str(a.get(k)).lower() for k in ("bssid", "canal"))  # noqa: E731
    for tipo, campos in ALERTAS.items():
        buenas = {clave(a): a for a in p.u3_e1_alertas(tramas, autorizados) if a["tipo"] == tipo}
        dadas = [a for a in lista if a["tipo"] == tipo]
        claves = [clave(a) for a in dadas]
        if faltan := len(buenas.keys() - set(claves)):
            yield f"{donde}: no avisa de {faltan} ataque(s) de tipo {tipo}"
        if sobran := len(set(claves) - buenas.keys()):
            yield f"{donde}: {sobran} alerta(s) de tipo {tipo} no corresponden a un ataque"
        if len(set(claves)) < len(claves):
            yield f"{donde}: hay más de una alerta de tipo {tipo} para el mismo punto de acceso"
        for campo in campos:
            if any(k in buenas and a.get(campo) != buenas[k][campo] for k, a in zip(claves, dadas) if campo != "bssid"):
                yield f"{donde}: en {tipo}, «{campo}» no es el que toca"


def ejecutar_detector(detector: str, casos: list[tuple[list[dict], list[dict]]]) -> Iterator[object]:
    """Lo que escribe el detector con cada caso, en un contenedor sin red ni permisos."""
    imagen = imagen_laboratorio()
    for tramas, autorizados in casos:
        texto = json.dumps([detector, "".join(json.dumps(t) + "\n" for t in tramas), json.dumps({"puntos_acceso": autorizados})])
        r = docker("run", "--rm", "-i", "--init", *LIMITES, "--network", "none", "--user", "65534", "-w", "/tmp", imagen, "timeout", "20", "python3", "-c",
                   "import json, os, sys\nfor n, t in zip(('detector.py', 'tramas.jsonl', 'autorizados.json'), json.load(sys.stdin)):\n"
                   "    open(n, 'w', encoding='utf-8').write(t)\n"
                   "os.execvp('python3', ['python3', 'detector.py', 'tramas.jsonl', 'autorizados.json'])", espera=40, entrada=texto)
        if r.codigo:
            raise Fallo(f"detector.py termina con error: {r.motivo}")
        try:
            yield json.loads(r.salida)
        except ValueError:
            raise Fallo("detector.py tiene que escribir solo el JSON de las alertas")


def u3_e1(c: Caso) -> Iterator[str]:
    tramas, autorizados = p.u3_e1_noche(p._azar(c.usuario, "u3-e1"))
    yield from alertas_mal(_json(c, "alertas.json"), tramas, autorizados, "alertas.json")
    for obtenido in ejecutar_detector(c.leer("detector.py"), [(tramas, autorizados)]):
        yield from alertas_mal(obtenido, tramas, autorizados, "detector.py, con noche.jsonl")


# --- U4 · Otras redes e informe -------------------------------------------------------------------

PALABRAS_RESUMEN = (40, 120)
TECNICAS = ("aes", "wpa", "wpa2", "wpa3", "psk", "pmf", "bssid", "ssid", "mac", "zigbee", "rfid", "nfc", "ble", "handshake", "hash", "trama",
            "tramas", "diccionario", "emparejamiento", "emparejar", "cifrado", "cifrada", "cifrados", "cifradas", "cifrar")


PISTAS = {
    "vulnerabilidad": "Copia de catalogo.json el nombre del fallo más concreto",
    "probabilidad": "Mira la tabla de LEEME.md y escríbelo en minúsculas",
    "impacto": "Mira la tabla de LEEME.md, usa solo la última línea de la nota y escríbelo en minúsculas",
    "medida": "Busca en catalogo.json la que quita la causa del fallo",
}


def _palabras(texto: str) -> list[str]:
    return re.findall(r"\w+", texto.lower())


def u4_e1(c: Caso) -> Iterator[str]:
    informe = _json(c, "informe.json")
    resumen, hallazgos, bien = (informe.get(k) for k in ("resumen", "hallazgos", "sistemas_sin_hallazgos"))
    if not isinstance(resumen, str) or not isinstance(hallazgos, list) or not isinstance(bien, list) \
            or any(not isinstance(h, dict) for h in hallazgos):
        raise Fallo("informe.json no sigue la plantilla: «resumen» es un texto, y «hallazgos» y «sistemas_sin_hallazgos», listas")
    minimo, maximo = PALABRAS_RESUMEN
    if not minimo <= (n := len(_palabras(resumen))) <= maximo:
        yield f"resumen: tiene {n} palabras, y tiene que tener entre {minimo} y {maximo}"
    if usadas := sorted(set(_palabras(resumen)) & set(TECNICAS)):
        yield f"resumen: lo lee la dirección, así que explica sin usarlas estas palabras técnicas: {', '.join(usadas)}"
    sistemas = {s["sistema"]: s for s in p.u4_e1_sistemas(c.usuario)}
    dichos = [str(h.get("sistema")) for h in hallazgos] + [str(s) for s in bien]
    for nombre in sorted(set(dichos)):
        if nombre not in sistemas:
            yield f"«{nombre}» no es ninguno de los sistemas de LEEME.md" if nombre else "hallazgos: hay una ficha sin rellenar"
        elif not sistemas[nombre]["en_alcance"]:
            yield f"{nombre}: no es del hospital, así que no puede salir en el informe"
        elif dichos.count(nombre) > 1:
            yield f"{nombre}: sale más de una vez"
    if faltan := [n for n, s in sistemas.items() if s["en_alcance"] and n not in dichos]:
        yield f"faltan en el informe: {', '.join(faltan)}"
    for h in hallazgos:
        s = sistemas.get(str(h.get("sistema")))
        if s is None or not s["en_alcance"]:
            continue
        if not s["vulnerable"]:
            yield f"{s['sistema']}: la evidencia no demuestra ningún fallo"
            continue
        if _palabras(str(h.get("evidencia"))) != _palabras(s["evidencia"]):
            yield f"{s['sistema']}: «evidencia» no es la línea que demuestra el fallo, copiada entera"
        for campo in ("vulnerabilidad", "probabilidad", "impacto", "medida"):
            if h.get(campo) != s[campo]:
                yield f"{s['sistema']}: «{campo}» no es lo que toca. {PISTAS[campo]}"
        if h.get("riesgo") != p.RIESGO.get((str(h.get("probabilidad")), str(h.get("impacto")))):
            yield f"{s['sistema']}: «riesgo» no es el que sale en la tabla con esa probabilidad y ese impacto"
    for nombre in bien:
        if (s := sistemas.get(str(nombre))) and s["en_alcance"] and s["vulnerable"]:
            yield f"{nombre}: la evidencia demuestra un fallo, así que es un hallazgo"
    orden = [("alto", "medio", "bajo").index(h["riesgo"]) for h in hallazgos if h.get("riesgo") in ("alto", "medio", "bajo")]
    if orden != sorted(orden):
        yield "hallazgos: van primero los de riesgo alto, después los de medio y al final los de bajo"


COMPROBACIONES: dict[str, Comprobacion] = {"u1-e1": u1_e1, "u2-e1": u2_e1, "u3-e1": u3_e1, "u4-e1": u4_e1}
