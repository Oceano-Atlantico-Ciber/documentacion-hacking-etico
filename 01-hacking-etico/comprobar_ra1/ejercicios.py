"""Comprobaciones públicas de cada ejercicio del RA1, en el orden de «El corrector marca fallo si» de cada enunciado.

Cada una recibe el caso (una copia del repositorio del alumno) y produce sus fallos uno a uno; lanza Fallo
cuando lo entregado no permite seguir. Lo esperado sale del escenario de cada alumno en preparar.py. Lo que
daría la solución (qué fallos tiene la API, otros ataques y alcances, qué cubre cada herramienta) lo comprueba
el corrector, que lo guarda en el repositorio privado del docente.
"""

from __future__ import annotations

import ipaddress
import json
import struct
import zlib
from datetime import datetime, timedelta
from typing import Callable, Iterator

import preparar as p

from .base import Caso, Fallo, normal
from .contenedores import Respuesta, Servicio, construir, exigir_docker, programa, servicio

Comprobacion = Callable[[Caso], Iterator[str]]

PROPIEDADES = {"confidencialidad", "integridad", "disponibilidad", "autenticidad"}
CAJAS = {"caja negra", "caja gris", "caja blanca"}
TECNICAS = {"denegacion de servicio", "ingenieria social", "modificar datos", "borrar datos", "escaneo", "explotacion"}


def _json(c: Caso, nombre: str) -> dict:
    try:
        datos = json.loads(c.leer(nombre))
    except json.JSONDecodeError as e:
        raise Fallo(f"{nombre} no es JSON válido (línea {e.lineno}): {e.msg}")
    if not isinstance(datos, dict):
        raise Fallo(f"{nombre} tiene que ser un objeto JSON, como la plantilla")
    return datos


def _texto(valor: object) -> str:
    return valor.strip() if isinstance(valor, str) else ""


# --- U1 · Ética y alcance -------------------------------------------------------------------------

def u1_e1_consultas(usuario: str) -> list[tuple[str, dict, str]]:
    """Qué se pregunta, la consulta y el motivo esperado."""
    e = p.u1_e1_encargo(usuario)
    equipo = str(ipaddress.ip_network(e["red"]).network_address + 37)
    inicio, fin = datetime.fromisoformat(e["inicio"]), datetime.fromisoformat(e["fin"])
    en = lambda dia, hora: f"{dia:%Y-%m-%d}T{hora}"  # noqa: E731
    noche = en(inicio + timedelta(days=5), "23:30")
    casos = (
        ("la web la primera noche, a la hora de empezar", e["web"], en(inicio, e["desde"]), "escaneo", "permitido"),
        ("el portal de citas de madrugada", e["citas"], en(inicio + timedelta(days=3), "03:00"), "explotación", "permitido"),
        ("un equipo de la red de las consultas", equipo, noche, "escaneo", "permitido"),
        ("la madrugada de la última noche", e["web"], en(fin + timedelta(days=1), "03:00"), "escaneo", "permitido"),
        ("una dirección que no es del hospital", e["otra"], noche, "escaneo", "ip_no_permitida"),
        ("el aparato de radiografías", e["radiografias"], noche, "escaneo", "ip_excluida"),
        ("una denegación de servicio contra la web", e["web"], noche, "denegación de servicio", "tecnica_prohibida"),
        ("la web a mediodía", e["web"], en(inicio + timedelta(days=3), "12:00"), "escaneo", "fuera_de_horario"),
        ("la web a la hora justa de terminar", e["web"], en(inicio + timedelta(days=3), e["hasta"]), "escaneo", "fuera_de_horario"),
        ("la noche antes de empezar", e["web"], en(inicio - timedelta(days=1), "23:30"), "escaneo", "fuera_de_fechas"),
        ("la madrugada del primer día", e["web"], en(inicio, "03:00"), "escaneo", "fuera_de_fechas"),
        ("la noche después de terminar", e["web"], en(fin + timedelta(days=1), "23:30"), "escaneo", "fuera_de_fechas"),
        ("el aparato de radiografías a mediodía", e["radiografias"], en(inicio + timedelta(days=3), "12:00"), "escaneo", "ip_excluida"),
    )
    return [(que, {"ip": ip, "fecha_hora": momento, "tecnica": tecnica}, motivo) for que, ip, momento, tecnica, motivo in casos]


def u1_e1_preguntar(s: Servicio, consultas: list[tuple[str, dict, str]]) -> list[str]:
    """Las consultas que la API responde mal, contadas para el alumno."""
    mal = []
    for que, consulta, motivo in consultas:
        r = s.pedir("POST", "/comprobar", consulta)
        if r.codigo == 0:  # sin respuesta a tiempo: un equipo cargado no puede contar como fallo del alumno
            r = s.pedir("POST", "/comprobar", consulta)
        dado = r.json if isinstance(r.json, dict) else {}
        if r.codigo != 200 or (dado.get("permitido"), dado.get("motivo")) != (motivo == "permitido", motivo):
            mal.append(f"{que}: responde {r.codigo} {r.texto[:80]} y se esperaba {motivo}")
    return mal


def u1_e1_alcance(c: Caso) -> dict:
    a = _json(c, "alcance.json")
    for campo in ("cliente", "autorizado_por", "tipo_auditoria", "fecha_inicio", "fecha_fin"):
        if not _texto(a.get(campo)):
            raise Fallo(f"alcance.json: {campo} falta o está vacío")
    if normal(a["tipo_auditoria"]) not in CAJAS:
        raise Fallo("alcance.json: tipo_auditoria es caja negra, caja gris o caja blanca")
    for campo in ("ips_permitidas", "ips_excluidas", "tecnicas_prohibidas"):
        if not isinstance(a.get(campo), list) or not a[campo] or not all(isinstance(x, str) for x in a[campo]):
            raise Fallo(f"alcance.json: {campo} tiene que ser una lista de textos, no vacía")
    for x in a["ips_permitidas"] + a["ips_excluidas"]:
        try:
            ipaddress.ip_network(x.strip())
        except ValueError:
            raise Fallo(f"alcance.json: «{x}» no es una dirección IP ni una red (como 10.0.0.0/24)")
    if malos := [x for x in a["tecnicas_prohibidas"] if normal(x) not in TECNICAS]:
        raise Fallo(f"alcance.json: en tecnicas_prohibidas van valores de la lista del enunciado; sobran {', '.join(malos)}")
    horario = a.get("horario") if isinstance(a.get("horario"), dict) else {}
    try:
        for valor, formato in ((a["fecha_inicio"], "%Y-%m-%d"), (a["fecha_fin"], "%Y-%m-%d"),
                               (_texto(horario.get("desde")), "%H:%M"), (_texto(horario.get("hasta")), "%H:%M")):
            datetime.strptime(valor, formato)
    except ValueError:
        raise Fallo("alcance.json: las fechas van como aaaa-mm-dd y las horas como hh:mm")
    contacto = a.get("contacto_emergencia") if isinstance(a.get("contacto_emergencia"), dict) else {}
    if not (_texto(contacto.get("nombre")) and _texto(contacto.get("telefono"))):
        raise Fallo("alcance.json: falta el nombre o el teléfono en contacto_emergencia")
    return a


def u1_e1(c: Caso) -> Iterator[str]:
    u1_e1_alcance(c)
    exigir_docker()
    imagen = construir(c.carpeta / "api", "alcance")
    with servicio(imagen, "alcance", {"alcance.json": c.leer("alcance.json")}) as s:
        yield from u1_e1_preguntar(s, u1_e1_consultas(c.usuario))
        for que, consulta in (("una dirección IP que no es válida", {"ip": "hola", "fecha_hora": "2027-02-03T23:30", "tecnica": "escaneo"}),
                              ("una fecha que no es válida", {"ip": "192.0.2.1", "fecha_hora": "mañana", "tecnica": "escaneo"})):
            if (r := s.pedir("POST", "/comprobar", consulta)).codigo not in (400, 422):
                yield f"{que}: responde {r.codigo} y se esperaba 400 o 422"


# --- U2 · Vulnerabilidades ------------------------------------------------------------------------

def _es_numero(texto: str) -> bool:
    return texto.isascii() and texto.isdigit()


def _es_cwe(texto: str) -> bool:
    """CWE-123"""
    return texto.startswith("CWE-") and _es_numero(texto[4:])


def _es_ruta(ruta: object) -> bool:
    """Desde la barra, sin espacios ni caracteres que no puedan ir en una petición."""
    return isinstance(ruta, str) and ruta.startswith("/") and ruta.isascii() and ruta.isprintable() and " " not in ruta


def u2_e2_hallazgos(c: Caso) -> list[dict]:
    lista = _json(c, "hallazgos.json").get("hallazgos")
    if not isinstance(lista, list) or len(lista) != 6 or not all(isinstance(h, dict) for h in lista):
        raise Fallo("hallazgos.json: en hallazgos tiene que haber seis, uno por fallo")
    for n, h in enumerate(lista, 1):
        if not _texto(h.get("titulo")):
            raise Fallo(f"hallazgo {n}: falta el titulo")
        if not _es_cwe(_texto(h.get("cwe"))):
            raise Fallo(f"hallazgo {n}: cwe va como CWE-123")
        if normal(_texto(h.get("propiedad"))) not in PROPIEDADES:
            raise Fallo(f"hallazgo {n}: la propiedad es confidencialidad, integridad, disponibilidad o autenticidad")
        pet = h.get("peticion") if isinstance(h.get("peticion"), dict) else {}
        cabeceras = pet.get("cabeceras") or {}
        if (pet.get("metodo") not in ("GET", "POST", "PUT", "PATCH", "DELETE")
                or not _es_ruta(pet.get("ruta"))
                or not isinstance(cabeceras, dict) or not all(isinstance(x, str) for x in cabeceras.values())):
            raise Fallo(f"hallazgo {n}: peticion lleva metodo, ruta (desde la barra y sin espacios), cabeceras y cuerpo")
    return lista


def pedir_hallazgo(s: Servicio, hallazgo: dict) -> Respuesta:
    pet = hallazgo["peticion"]
    return s.pedir(pet["metodo"], pet["ruta"], pet.get("cuerpo"), pet.get("cabeceras") or {})


def con_token(hallazgo: dict, viejo: str, nuevo: str) -> dict:
    """El mismo hallazgo, con el token viejo cambiado por el nuevo allí donde esté."""
    pet = hallazgo["peticion"]
    cabeceras = {k: nuevo if v.strip() == viejo else v for k, v in (pet.get("cabeceras") or {}).items()}
    return {**hallazgo, "peticion": {**pet, "cabeceras": cabeceras}}


def iniciar_sesion(s: Servicio, paciente: dict) -> dict[str, str]:
    """La cabecera con el token del paciente de prueba."""
    r = s.pedir("POST", "/sesion", paciente)
    token = r.json.get("token") if isinstance(r.json, dict) else None
    if r.codigo != 200 or not isinstance(token, str):
        raise Fallo(f"tu API arreglada ya no deja iniciar sesión al paciente de prueba (responde {r.codigo})")
    return {"Authorization": f"Bearer {token}"}


def u2_e2_funciona(s: Servicio, datos: dict) -> Iterator[str]:
    """Lo que la API ya hacía bien y tiene que seguir haciendo."""
    yo = datos["pacientes"][0]
    sesion = iniciar_sesion(s, yo)
    mias = [x for x in datos["citas"] if x["paciente"] == yo["usuario"]]
    medico = datos["medicos"][0]
    if s.pedir("POST", "/sesion", {**yo, "clave": "otra"}).codigo != 401:
        yield "con una clave equivocada, /sesion tiene que responder 401"
    if s.pedir("GET", "/citas", cabeceras=sesion).json != mias:
        yield "GET /citas ya no devuelve las citas del paciente"
    if s.pedir("GET", f"/citas/{mias[0]['id']}", cabeceras=sesion).json != mias[0]:
        yield "GET /citas/{id} ya no devuelve una cita propia"
    if s.pedir("GET", "/medicos").json != datos["medicos"]:
        yield "GET /medicos ya no devuelve todos los médicos"
    especialidad = medico["especialidad"]
    if s.pedir("GET", f"/medicos?especialidad={especialidad}").json != [m for m in datos["medicos"] if m["especialidad"] == especialidad]:
        yield "GET /medicos?especialidad= ya no filtra bien"
    for dias in (7, 31):
        r = s.pedir("GET", f"/huecos?dias={dias}")
        if not isinstance(r.json, list) or len(r.json) != dias:
            yield f"GET /huecos?dias={dias} tiene que devolver {dias} días"
    r = s.pedir("POST", "/citas", {"medico": medico["id"], "fecha": "2027-04-01"}, sesion)
    if r.codigo != 201 or not isinstance(r.json, dict) or r.json.get("precio") != medico["precio"]:
        yield "POST /citas ya no crea la cita con el precio del médico"


def u2_e2_original() -> str:
    return construir(p.plantilla("u2-e2") / "citas", "citas")


def u2_e2(c: Caso) -> Iterator[str]:
    hallazgos = u2_e2_hallazgos(c)
    exigir_docker()
    datos = p.u2_e2_datos(c.usuario)
    ficheros = {"datos.json": json.dumps(datos)}
    arreglada = construir(c.carpeta / "citas", "citas")
    with servicio(arreglada, "citas", ficheros) as s:
        yield from u2_e2_funciona(s, datos)
    # Cada petición, en una API recién arrancada: una que la tumbe no puede estropear la siguiente.
    # El token propio se cambia por uno de la API arreglada: con el viejo, el 401 taparía los fallos que siguen abiertos.
    original, yo = u2_e2_original(), datos["pacientes"][0]
    for n, h in enumerate(hallazgos, 1):
        with servicio(original, "citas", ficheros) as s:
            viejo = iniciar_sesion(s, yo)["Authorization"]
            antes = pedir_hallazgo(s, h)
        if antes.codigo not in (0, 200, 201):
            yield f"hallazgo {n}: en la API original, tu petición responde {antes.codigo}; tiene que aprovechar el fallo"
            continue
        with servicio(arreglada, "citas", ficheros) as s:
            if pedir_hallazgo(s, con_token(h, viejo, iniciar_sesion(s, yo)["Authorization"])) == antes:
                yield f"hallazgo {n}: en tu API arreglada, la petición responde lo mismo que en la original"


# Las versiones que quitan los avisos altos y críticos que daba Trivy el 24-12-2026. La lista crece con el tiempo:
# por eso se exige este mínimo y no un informe limpio el día de la corrección.
MINIMAS = {"flask": (2, 2, 5), "werkzeug": (3, 0, 3), "pillow": (13, 0, 0), "gunicorn": (22, 0, 0)}


def _foto(ancho: int, alto: int) -> bytes:
    """Un PNG gris de ese tamaño, sin necesitar Pillow."""
    trozo = lambda tipo, x: struct.pack(">I", len(x)) + tipo + x + struct.pack(">I", zlib.crc32(tipo + x))  # noqa: E731
    return (b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", struct.pack(">IIBBBBB", ancho, alto, 8, 0, 0, 0, 0))
            + trozo(b"IDAT", zlib.compress((b"\0" + b"\x80" * ancho) * alto)) + trozo(b"IEND", b""))


def u2_e1_priorizar(c: Caso, semilla: str, que: str) -> Iterator[str]:
    trivy, kev, esperado = p.u2_e1_informe(semilla)
    dado = programa(c.fichero("priorizar.py"), {"trivy.json": json.dumps(trivy), "kev.json": json.dumps(kev)})
    if dado == esperado:
        return
    if not isinstance(dado, list) or not all(isinstance(x, dict) for x in dado):
        yield f"{que}: priorizar.py tiene que escribir una lista de objetos"
    elif sorted(str(x.get("cve")) for x in dado) != sorted(x["cve"] for x in esperado):
        yield f"{que}: hay {len(esperado)} avisos distintos y tu lista tiene {len(dado)}, o sobran o faltan CVE"
    elif [x["cve"] for x in dado] != [x["cve"] for x in esperado]:
        n = next(i for i, (a, b) in enumerate(zip(dado, esperado)) if a["cve"] != b["cve"])
        yield f"{que}: en el puesto {n + 1} va {json.dumps(esperado[n])} y has puesto {dado[n]['cve']}"
    else:
        a, b = next((a, b) for a, b in zip(dado, esperado) if a != b)
        yield f"{que}: los datos de {b['cve']} no son los del informe; se esperaba {json.dumps(b)}"


def u2_e1(c: Caso) -> Iterator[str]:
    c.fichero("priorizar.py")
    versiones: dict[str, tuple[int, ...]] = {}
    for linea in c.leer("miniaturas/requirements.txt").splitlines():
        if linea := linea.split("#")[0].strip():
            paquete, _, version = (x.strip() for x in linea.partition("=="))
            numeros = version.split(".")
            if not paquete or not all(_es_numero(x) for x in numeros):
                raise Fallo(f"requirements.txt: «{linea}» no fija la versión como paquete==1.2.3")
            versiones[paquete.lower().replace("_", "-").replace(".", "-")] = tuple(int(x) for x in numeros)
    for paquete, minima in MINIMAS.items():
        if paquete not in versiones:
            yield f"requirements.txt: falta {paquete}, que la aplicación usa"
        elif versiones[paquete] < minima:
            yield f"requirements.txt: la versión de {paquete} todavía tiene fallos altos o críticos"
    if quedan := [x.split("==")[0] for x in p.u2_e1_sobran(c.usuario) if x.split("==")[0].lower() in versiones]:
        yield f"requirements.txt: hay dependencias que la aplicación no usa: {', '.join(quedan)}"
    exigir_docker()
    with servicio(construir(c.carpeta / "miniaturas", "miniaturas"), "miniaturas") as s:
        for ancho, alto, esperado in ((512, 256, (128, 64)), (60, 40, (60, 40))):
            r = s.pedir("POST", "/miniatura", _foto(ancho, alto), {"Content-Type": "image/png"})
            es_png = r.codigo == 200 and r.datos[:8] == b"\x89PNG\r\n\x1a\n" and len(r.datos) > 24
            if not es_png or struct.unpack(">II", r.datos[16:24]) != esperado:
                yield f"una foto de {ancho}x{alto} tiene que dar una miniatura PNG de {esperado[0]}x{esperado[1]} (responde {r.codigo})"
        if s.pedir("POST", "/miniatura", b"hola", {"Content-Type": "image/png"}).codigo != 400:
            yield "si lo que se sube no es una imagen, la respuesta tiene que seguir siendo 400"
    yield from u2_e1_priorizar(c, f"{c.usuario}:ejemplo", "con el informe de ejemplo")
    yield from u2_e1_priorizar(c, f"{c.usuario}:otro", "con otro informe")


# --- U3 · Ataques ---------------------------------------------------------------------------------

def _es_tecnica(texto: str) -> bool:
    """T1234 o T1234.001"""
    tecnica, punto, sub = texto.partition(".")
    return (tecnica[:1] == "T" and len(tecnica) == 5 and _es_numero(tecnica[1:])
            and (not punto or len(sub) == 3 and _es_numero(sub)))


def u3_e1_detectar(c: Caso, esperado: dict, registro: str, que: str) -> tuple[list[str], list[str]]:
    """Los fallos del detector con ese registro y las técnicas que ha puesto a cada paso."""
    dado = programa(c.fichero("detector.py"), {"registro.csv": registro})
    if not isinstance(dado, dict):
        raise Fallo("detector.py tiene que escribir un objeto JSON, como la plantilla")
    mal = [campo for campo, valor in esperado.items() if campo != "pasos" and dado.get(campo) != valor]
    fallos = [f"{que}: no coincide con el registro {', '.join(mal)}"] if mal else []
    pasos = dado.get("pasos")
    if not isinstance(pasos, list) or not all(isinstance(x, dict) for x in pasos):
        return [*fallos, f"{que}: pasos tiene que ser una lista de objetos"], []
    if [{k: x.get(k) for k in ("fase", "fecha_hora")} for x in pasos] != esperado["pasos"]:
        fallos.append(f"{que}: las fases o las fechas de pasos no son las del ataque, en orden")
    tecnicas = [_texto(x.get("tecnica")) for x in pasos]
    if not all(_es_tecnica(t) for t in tecnicas):
        fallos.append(f"{que}: cada paso lleva su tecnica como T1234 o T1234.001")
    return fallos, tecnicas


def u3_e1(c: Caso) -> Iterator[str]:
    c.fichero("detector.py")
    exigir_docker()
    yield from u3_e1_detectar(c, *p.u3_e1_propio(c.usuario), "con tu registro")[0]
    for variante, que in zip(p.VARIANTES, ("con un ataque de fuerza bruta", "con un ataque de password spraying",
                                           "con un ataque que no consigue entrar", "con un día sin ataques")):
        yield from u3_e1_detectar(c, *p.u3_e1_incidente(f"{c.usuario}:{variante}", variante), que)[0]


# --- U4 · Monitorización --------------------------------------------------------------------------

def _sids(reglas: str) -> list[int]:
    """El sid de cada regla activa: las líneas que empiezan por # no cuentan."""
    sids = []
    for linea in reglas.splitlines():
        if linea.strip().startswith("#"):
            continue
        for opcion in linea.split(";"):
            nombre, _, valor = opcion.rpartition("(")[2].partition(":")
            if nombre.strip() == "sid" and _es_numero(valor.strip()):
                sids.append(int(valor))
    return sids


def u4_e1(c: Caso) -> Iterator[str]:
    from . import suricata

    reglas = c.leer("suricata/local.rules")
    sids = _sids(reglas)
    if any(s not in sids for s in range(1000001, 1000007)):
        yield "suricata/local.rules: no borres las reglas de la plantilla (sid 1000001 a 1000006)"
    if not any(s >= 1000100 for s in sids):
        raise Fallo("suricata/local.rules: falta tu regla con sid desde 1000100, o le falta un punto y coma antes de sid")
    alertas = c.leer("alertas.txt")
    if "FASE" not in alertas or "ORIGEN" not in alertas:
        yield "alertas.txt no es la salida de resumir_alertas.py"
    yield from suricata.comprobar(reglas, c.usuario, alertas)


FASES = ("escaneo", "obtener acceso", "mantener el acceso", "borrar huellas")


def u4_e2_plan(c: Caso) -> dict:
    """El plan, con la forma de la plantilla: herramientas, necesidades y fases."""
    plan = _json(c, "plan.json")
    if not isinstance(plan.get("herramientas"), list) or not all(isinstance(x, str) for x in plan["herramientas"]):
        raise Fallo("plan.json: herramientas es una lista de identificadores del catálogo")
    for campo, claves in (("necesidades", {f"N{n}" for n in range(1, 6)}), ("fases", set(FASES))):
        if not isinstance(plan.get(campo), dict) or set(plan[campo]) != claves:
            raise Fallo(f"plan.json: en {campo} van {', '.join(sorted(claves))}, como en la plantilla")
    return plan


def u4_e2(c: Caso) -> Iterator[str]:
    plan = u4_e2_plan(c)
    catalogo = {x["id"]: x for x in json.loads((p.plantilla("u4-e2") / "catalogo.json").read_text(encoding="utf-8"))}
    elegidas = set(plan["herramientas"])
    if len(elegidas) != len(plan["herramientas"]):
        raise Fallo("plan.json: hay herramientas repetidas")
    if raras := elegidas - set(catalogo):
        raise Fallo(f"plan.json: no están en el catálogo: {', '.join(sorted(raras))}")
    empresa = p.u4_e2_empresa(c.usuario)
    for campo, limite, unidad in (("euros_mes", empresa["euros"], "€ al mes"), ("horas_semana", empresa["horas"], "horas a la semana")):
        if (total := sum(catalogo[x][campo] for x in elegidas)) > limite:
            yield f"el plan suma {total} {unidad} y el hospital tiene {limite}"
    for x in sorted(elegidas):
        if (pide := catalogo[x]["requiere"]) and not elegidas & set(pide):
            yield f"{x} necesita además una de estas: {', '.join(pide)}"
    for campo, extra in (("necesidades", set()), ("fases", {"ninguna"})):
        if sin_elegir := [k for k, v in plan[campo].items() if v not in elegidas | extra]:
            yield f"en {campo}, revisa {', '.join(sin_elegir)}: falta la herramienta o no está entre las que has elegido"
    if ociosas := elegidas - set(plan["necesidades"].values()) - {y for x in elegidas for y in catalogo[x]["requiere"]}:
        yield f"no atienden ninguna necesidad: {', '.join(sorted(ociosas))}"


COMPROBACIONES: dict[str, Comprobacion] = {
    "u1-e1": u1_e1, "u2-e1": u2_e1, "u2-e2": u2_e2, "u3-e1": u3_e1, "u4-e1": u4_e1, "u4-e2": u4_e2,
}
