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
from urllib.parse import urlencode

AQUI = Path(__file__).resolve().parent
RAIZ = "ra3"
UNIDADES = {"u1": "01-linux-y-redes", "u2": "02-reconocimiento-e-ingenieria-social", "u3": "03-escaneo-e-inventario",
            "u4": "04-interceptar-y-modificar-trafico", "u5": "05-explotacion-y-escalada", "u6": "06-defensa-y-auditoria-final"}
EJERCICIOS = ("u1-e1", "u2-e1", "u3-e1", "u4-e1", "u4-e2", "u5-e1", "u5-e2", "u6-e1")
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


def _equipos(**equipos: dict | None) -> dict[str, str]:
    """Lo mismo cuando hay varios equipos: cada uno en su carpeta. None si ese equipo no tiene datos propios."""
    return {ruta.replace("laboratorio/", f"laboratorio/{nombre}/", 1): texto for nombre, datos in equipos.items()
            for ruta, texto in _equipo(nombre, datos or {}).items() if datos is not None or not ruta.endswith(f"/{nombre}.dat")}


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


# --- U2 · Reconocimiento e ingeniería social ------------------------------------------------------

DOMINIO, PROVEEDOR = "hospital-valdesol.example", "avisos-cita.example"
NOMBRES_WEB = ("citas", "resultados", "formacion", "proveedores", "pruebas", "biblioteca", "donantes", "encuestas")
NOMBRES_INTERNOS = ("vpn", "intranet", "turnos", "inventario")
NOMBRES_CORREO = ("correo", "mail", "mx1", "buzon")
APELLIDOS = ("soler", "vidal", "romero", "ortega", "pascual", "navarro", "iglesias", "campos")
PROGRAMAS = {  # por el sitio donde se descubren
    "oferta": {"PostgreSQL": ("14.9", "15.4", "16.1"), "Apache": ("2.4.49", "2.4.57", "2.4.62"), "Tomcat": ("9.0.80", "10.1.16", "10.1.30")},
    "foro": {"Nextcloud": ("27.1.2", "28.0.4", "29.0.1"), "GLPI": ("10.0.9", "10.0.12", "10.0.15"), "Moodle": ("4.1.5", "4.3.2", "4.4.1")},
    "documento": {"LibreOffice": ("7.4.7", "7.6.4", "24.2.1"), "Scribus": ("1.5.8", "1.6.0", "1.6.1")},
    "noticia": {"WordPress": ("5.9.3", "6.2.1", "6.4.3"), "Joomla": ("3.10.11", "4.3.4", "4.4.1"), "Drupal": ("9.5.10", "10.1.4", "10.2.2")},
}


def u2_e1_hospital(usuario: str) -> dict:
    """Lo que las fuentes públicas saben del hospital. Hay nombres que ya no existen, datos de otros y un programa que ya no usa."""
    azar = _azar(usuario, "u2-e1")
    ips = iter(f"203.0.113.{n}" for n in azar.sample(range(10, 250), 12))
    completo = lambda n: f"{n}.{DOMINIO}"  # noqa: E731
    web = azar.sample(NOMBRES_WEB, 5)
    vivos, retirados = ["www", *web[:azar.randint(2, 3)]], web[3:]
    interno, buzon = azar.choice(NOMBRES_INTERNOS), azar.choice(NOMBRES_CORREO)
    subdominios = [{"nombre": completo(n), "direccion_ip": next(ips)} for n in (*vivos, interno, buzon)]
    fecha = lambda: f"{azar.randint(2023, 2026)}-{azar.randint(1, 12):02d}-{azar.randint(1, 28):02d}"  # noqa: E731
    certificados = [{"emitido": fecha(), "nombre": n} for n in (DOMINIO, f"*.{DOMINIO}", *map(completo, (*vivos, *retirados)),
                                                               f"citas.clinica-{DOMINIO}")]
    azar.shuffle(certificados)
    personas = [f"{n[0]}.{a}@{DOMINIO}" for n, a in zip(azar.sample(PERSONAS, 2), azar.sample(APELLIDOS, 2))]
    contacto, empleo = f"{azar.choice(('info', 'contacto', 'atencion'))}@{DOMINIO}", f"{azar.choice(('empleo', 'seleccion', 'personal'))}@{DOMINIO}"
    programas = [{"nombre": n, "version": azar.choice(PROGRAMAS[sitio][n])}
                 for sitio, cuantos in (("oferta", 2), ("foro", 1), ("documento", 1), ("noticia", 1)) for n in azar.sample(list(PROGRAMAS[sitio]), cuantos)]
    p1, p2, p3, p4, viejo = (f"{x['nombre']} {x['version']}" for x in programas)
    paginas = [
        {"titulo": "Técnico de sistemas para hospital", "direccion": "https://empleo-sanitario.example/ofertas/4471",
         "texto": f"El Hospital Valdesol busca un técnico de sistemas.\nSe pide experiencia con {p1} y {p2}, que son los que usamos a diario.\n"
                  f"Envía tu currículum a {empleo}. Dudas sobre este portal: ayuda@empleo-sanitario.example"},
        {"titulo": "Error al actualizar", "direccion": "https://foro-sistemas.example/tema/90210",
         "texto": f"Hola a todos. Tenemos {p3} en {completo(interno)} y desde ayer no arranca.\n¿A alguien le ha pasado? "
                  f"Podéis escribirme a {personas[0]}.\n\nRespuesta de otro usuario: a mí me pasó y lo arreglé reinstalando. Soy m.lozano@otra-empresa.example"},
        {"titulo": "Guía para pacientes (PDF)", "direccion": f"https://www.{DOMINIO}/guia-pacientes.pdf",
         "texto": f"Guía para pacientes del Hospital Valdesol.\nPara cualquier consulta, {contacto}.\n\n"
                  f"Propiedades del documento\n  Autor: {personas[1]}\n  Creado con: {p4}"},
        {"titulo": "El Hospital Valdesol estrena página web", "direccion": "https://diario-local.example/noticias/valdesol-web",
         "texto": f"El hospital ha dejado de usar {viejo}, el programa con el que funcionaba su página desde hacía años. La nueva web ya está en www.{DOMINIO}.\n"
                  f"Redacción: redaccion@diario-local.example"},
    ]
    azar.shuffle(paginas)
    dns_proveedor = f"v=spf1 ip4:198.51.100.{azar.randrange(16, 240, 16)}/28 -all"
    red_proveedor = dns_proveedor.split("ip4:")[1].split("/")[0]
    ip_proveedor = red_proveedor.rpartition(".")[0] + "." + str(int(red_proveedor.rpartition(".")[2]) + azar.randint(1, 14))
    ip_buzon = subdominios[-1]["direccion_ip"]
    correo = {
        "dominio": DOMINIO,
        "dns": {"mx": {DOMINIO: [ip_buzon]}, "spf": {PROVEEDOR: dns_proveedor},
                "a": {DOMINIO: [subdominios[0]["direccion_ip"]], **{s["nombre"]: [s["direccion_ip"]] for s in subdominios}}},
        "correos": [
            {"que": "Correo del servidor del hospital", "ip": ip_buzon, "remitente": DOMINIO, "debe": "entregado"},
            {"que": "Aviso de cita del proveedor", "ip": ip_proveedor, "remitente": DOMINIO, "debe": "entregado"},
            {"que": "Correo falso desde otro equipo", "ip": f"192.0.2.{azar.randint(1, 254)}", "remitente": DOMINIO, "debe": "rechazado"},
            {"que": "Correo falso desde la web del hospital, que no envía correos", "ip": subdominios[0]["direccion_ip"], "remitente": DOMINIO, "debe": "rechazado"},
            {"que": "Correo falso con un subdominio inventado", "ip": f"192.0.2.{azar.randint(1, 254)}", "remitente": f"facturas.{DOMINIO}", "debe": "rechazado"},
        ]}
    return {"dominio": DOMINIO, "servidor_correo": completo(buzon), "subdominios": subdominios, "retirados": [completo(n) for n in retirados],
            "certificados": certificados, "paginas": paginas, "correos": [contacto, empleo, *personas], "programas": programas[:4], "programa_retirado": programas[4],
            "textos": {DOMINIO: "v=spf1 +all", PROVEEDOR: dns_proveedor}, "correo": correo}


def u2_e1(usuario: str) -> Mapping[str, str]:
    return {
        **_copiar("u2-e1", ".gitattributes", "docker-compose.yml", "informacion_publica.json", "registros_correo.json"),
        "LEEME.md": _leer("u2-e1", "LEEME.md").format(dominio=DOMINIO, proveedor=PROVEEDOR),
        **_equipo("fuentes", u2_e1_hospital(usuario)),
    }


# --- U3 · Escaneo e inventario --------------------------------------------------------------------

# Los nombres son los que escribe nmap. De cada programa, unas versiones con fallos conocidos y otras sin ellos.
VERSIONES = {
    "OpenSSH": (("8.9p1", "9.2p1", "9.6p1"), ("9.8p1", "9.9p1", "10.0p1")),
    "Apache httpd": (("2.4.49", "2.4.50"), ("2.4.62", "2.4.63")),
    "nginx": (("1.18.0", "1.20.0"), ("1.24.0", "1.26.3")),
    "vsftpd": (("2.3.4",), ("3.0.3", "3.0.5")),
    "ProFTPD": (("1.3.5",), ("1.3.8",)),
    "Exim smtpd": (("4.92", "4.94"), ("4.96", "4.98")),
}
AVISOS = (
    ("CVE-2024-6387", "OpenSSH", ("8.5p1", "8.6p1", "8.7p1", "8.8p1", "8.9p1", "9.0p1", "9.1p1", "9.2p1", "9.3p1", "9.4p1", "9.5p1", "9.6p1", "9.7p1")),
    ("CVE-2021-41773", "Apache httpd", ("2.4.49",)),
    ("CVE-2021-42013", "Apache httpd", ("2.4.49", "2.4.50")),
    ("CVE-2021-23017", "nginx", ("1.14.2", "1.16.1", "1.18.0", "1.20.0")),
    ("CVE-2011-2523", "vsftpd", ("2.3.4",)),
    ("CVE-2015-3306", "ProFTPD", ("1.3.5",)),
    ("CVE-2020-28017", "Exim smtpd", ("4.91", "4.92", "4.93", "4.94")),
)
CUENTAS = ("administracion", "almacen", "ana", "becario", "bruno", "carla", "citas", "compras", "diego", "elena", "farmacia", "fatima",
           "hugo", "irene", "jorge", "laboratorio", "lucia", "marcos", "nuria", "recepcion", "soporte", "urgencias")
TITULOS = ("Citas", "Resultados", "Turnos del personal", "Inventario de material", "Formación")
PUERTOS_ALTOS = (20222, 31022, 40022, 47080, 58080)  # fuera de los mil que nmap mira si no se le dice nada


def prefijo_red(azar: random.Random) -> str:
    return f"10.{azar.randint(60, 249)}.{azar.randint(1, 249)}"


def u3_e1_red(azar: random.Random, prefijo: str) -> dict:
    """Una red con equipos permitidos (del 1 al 127), dos excluidos y otro fuera del alcance."""
    numeros = azar.sample(range(5, 125), 7)
    vulnerables = iter(azar.sample((True, True, True, False, False, False), 6))

    def servicio(puerto: int, programa: str) -> dict:
        con, sin = VERSIONES[programa]
        datos = {"puerto": puerto, "programa": programa, "version": azar.choice(con if next(vulnerables) else sin)}
        return {**datos, "titulo": azar.choice(TITULOS)} if programa in ("Apache httpd", "nginx") else datos
    web, otra = azar.sample(("Apache httpd", "nginx"), 2)
    alto = azar.choice(PUERTOS_ALTOS)
    equipos = [[servicio(80, web), servicio(22, "OpenSSH")], [servicio(azar.choice((8080, 8000, 81)), otra)],
               [servicio(21, azar.choice(("vsftpd", "ProFTPD")))], [servicio(25, "Exim smtpd")]]
    equipos[azar.randrange(1, 4)].append(servicio(alto, otra if str(alto).endswith("080") else "OpenSSH"))
    azar.shuffle(equipos)
    permitidos = [{"direccion_ip": f"{prefijo}.{n}", "servicios": s} for n, s in zip(numeros, equipos)]
    excluidas = [f"{prefijo}.{n}" for n in numeros[4:6]]
    fuera = f"{prefijo}.{azar.randint(130, 190)}"
    web_abierta = [{"puerto": 80, "programa": "nginx", "version": "1.18.0", "titulo": "Monitor"}]
    return {"equipos": permitidos + [{"direccion_ip": ip, "servicios": web_abierta} for ip in (*excluidas, fuera)],
            "permitidos": [e["direccion_ip"] for e in permitidos], "ips_excluidas": excluidas, "no_permitidas": [*excluidas, fuera],
            "cuentas": sorted(azar.sample(CUENTAS, azar.randint(4, 7)))}


def u3_e1_ficheros(red: dict, prefijo: str) -> dict[str, str]:
    """Lo que el programa del alumno puede leer."""
    avisos = [{"id": i, "programa": programa, "versiones_afectadas": list(v)} for i, programa, v in AVISOS]
    return {"alcance.json": _json({"ips_permitidas": [f"{prefijo}.0/25"], "ips_excluidas": red["ips_excluidas"]}),
            "avisos.json": "[\n" + ",\n".join("  " + json.dumps(a) for a in avisos) + "\n]\n", "nombres.txt": "\n".join(CUENTAS) + "\n"}


def u3_e1(usuario: str) -> Mapping[str, str]:
    azar = _azar(usuario, "u3-e1")
    prefijo = prefijo_red(azar)
    red = u3_e1_red(azar, prefijo)
    return {**_copiar("u3-e1", ".gitattributes", "inventariar.py"), **u3_e1_ficheros(red, prefijo),
            **{n: _leer("u3-e1", n).replace("@PREFIJO@", prefijo) for n in ("docker-compose.yml", "LEEME.md")},
            **_equipos(auditor=None, red=red)}


# --- U4 · Interceptar y modificar tráfico ---------------------------------------------------------

PALABRAS_CLAVE = ("Verano", "Hospital", "Turno", "Pacientes", "Valdesol", "Cafe", "Lunes", "Planta")
FORMULARIOS = (("usuario", "clave"), ("user", "password"), ("username", "passwd"), ("login", "pass"), ("email", "password"))


def _clave(azar: random.Random) -> str:
    return azar.choice(PALABRAS_CLAVE) + str(azar.randint(10, 2099)) + azar.choice(("", "!", "*", "&", "+", "=", ":x"))


def u4_e1_trafico(azar: random.Random, hallazgos: bool = True) -> dict:
    """Conversaciones de una red de oficinas y las credenciales que se pueden leer en ellas. Sin hallazgos, solo hay ruido."""
    prefijo = prefijo_red(azar)
    numeros = iter(azar.sample(range(10, 250), 12))
    web, intranet, ficheros, seguro = (f"{prefijo}.{next(numeros)}" for _ in range(4))
    equipos = [f"{prefijo}.{next(numeros)}" for _ in range(6)]
    personas = iter(azar.sample(PERSONAS, 8))
    puertos = iter(azar.sample(range(49152, 65000), 40))
    conversaciones, credenciales = [], []

    def hablar(servidor: str, puerto: int, *mensajes: tuple[str, str | bytes]) -> None:
        conversaciones.append({"cliente": azar.choice(equipos), "puerto_cliente": next(puertos), "servidor": servidor, "puerto": puerto,
                               "mensajes": [(s, base64.b64encode(x if isinstance(x, bytes) else x.encode()).decode()) for s, x in mensajes]})

    def http(servidor: str, metodo: str, ruta: str, cabeceras: str = "", formulario: dict | None = None) -> None:
        cuerpo = urlencode(formulario) if formulario else ""
        if formulario:
            cabeceras += f"Content-Type: application/x-www-form-urlencoded\r\nContent-Length: {len(cuerpo)}\r\n"
        pagina = "<html><body>Hospital Valdesol</body></html>"
        hablar(servidor, 80, (">", f"{metodo} {ruta} HTTP/1.1\r\nHost: {servidor}\r\n{cabeceras}\r\n{cuerpo}"),
               ("<", f"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: {len(pagina)}\r\n\r\n{pagina}"))

    def ftp(usuario: str, clave: str, respuesta: str = "230 Login successful.") -> None:
        hablar(ficheros, 21, ("<", "220 Ficheros del hospital\r\n"), (">", f"USER {usuario}\r\n"), ("<", "331 Please specify the password.\r\n"),
               (">", f"PASS {clave}\r\n"), ("<", respuesta + "\r\n"), (">", "QUIT\r\n"), ("<", "221 Goodbye.\r\n"))

    def apuntar(protocolo: str, servidor: str, usuario: str, clave: str) -> None:
        credenciales.append({"protocolo": protocolo, "ip_servidor": servidor, "usuario": usuario, "clave": clave})
    if hallazgos:
        for campo_usuario, campo_clave in azar.sample(FORMULARIOS, 2):
            usuario = next(personas) + ("@hospital-valdesol.example" if campo_usuario == "email" else "")
            clave = _clave(azar)
            for _ in range(azar.randint(1, 2)):
                http(web, "POST", "/entrar", formulario={campo_usuario: usuario, campo_clave: clave, "recordar": "si"})
            apuntar("http", web, usuario, clave)
        for _ in range(azar.randint(1, 2)):
            usuario, clave = next(personas), _clave(azar)
            http(intranet, "GET", "/informes", f"Authorization: Basic {base64.b64encode(f'{usuario}:{clave}'.encode()).decode()}\r\n")
            apuntar("http", intranet, usuario, clave)
        for _ in range(2):
            usuario, clave = next(personas), _clave(azar)
            ftp(usuario, clave)
            apuntar("ftp", ficheros, usuario, clave)
    ftp("anonymous", "invitado@")
    http(web, "GET", "/horarios")
    http(web, "POST", "/buscar", formulario={"texto": "como cambiar mi clave", "pagina": "1"})
    http(web, "POST", "/avisos", formulario={"usuario": next(personas), "aviso": "turno de noche"})
    http(intranet, "GET", "/api/turnos", f"Authorization: Bearer {azar.getrandbits(128):032x}\r\n")
    for _ in range(2):  # HTTPS: se ve que hablan, pero no qué dicen
        hablar(seguro, 443, (">", b"\x17\x03\x03\x00\xa0" + azar.randbytes(160)), ("<", b"\x17\x03\x03\x01\x40" + azar.randbytes(320)))
    azar.shuffle(conversaciones)
    return {"conversaciones": conversaciones, "credenciales": credenciales}


def u4_e1(usuario: str) -> Mapping[str, str]:
    return {**_copiar("u4-e1", ".gitattributes", ".gitignore", "docker-compose.yml", "LEEME.md", "buscar_credenciales.py"),
            **_equipo("trafico", {"conversaciones": u4_e1_trafico(_azar(usuario, "u4-e1"))["conversaciones"]})}


AVISOS_FALSOS = ("La farmacia cierra hoy a las 15:00", "Recuerda cambiar tu turno de noche", "Hoy no hace falta firmar las recetas",
                 "El almacén abre mañana a las 9:00", "Llama a la extensión 4410 para confirmar")


def u4_e2_cambios(usuario: str) -> dict[str, str]:
    azar = _azar(usuario, "u4-e2")
    return {"DOSIS": str(azar.randint(20, 99)), "AVISO": azar.choice(AVISOS_FALSOS)}


def _rellenar(ejercicio: str, cambios: dict[str, str], *nombres: str) -> dict[str, str]:
    """Ficheros de la plantilla con sus @HUECOS@ cambiados."""
    sale = _copiar(ejercicio, *nombres)
    for clave, valor in cambios.items():
        sale = {n: texto.replace(f"@{clave}@", valor) for n, texto in sale.items()}
    return sale


def u4_e2(usuario: str) -> Mapping[str, str]:
    return {**_copiar("u4-e2", ".gitattributes", ".gitignore", "docker-compose.yml", "atacar.sh", "nginx.conf"),
            **_rellenar("u4-e2", u4_e2_cambios(usuario), "LEEME.md", "modificar.py"), **_equipos(empleado=None, web=None, intermediario=None)}


# --- U5 · Explotación y escalada de privilegios ---------------------------------------------------

def _prueba(azar: random.Random) -> str:
    """Un texto que solo se conoce si se ha llegado hasta él."""
    return f"valdesol-{azar.getrandbits(48):012x}"


def u5_e1_cambios(azar: random.Random) -> dict[str, str]:
    return {"DOCUMENTOS": azar.choice(("folletos", "documentos", "guias", "descargas", "pacientes", "ayuda")),
            "PROGRAMAS": azar.choice(("citas", "programas", "gestion", "servicios", "tramites", "formularios")), "PRUEBA": _prueba(azar)}


def u5_e1_web(cambios: dict[str, str]) -> dict[str, str]:
    """La web con el fallo: lo que hace falta para construirla."""
    return {**_copiar("u5-e1", "Dockerfile", "sitio/documentos/preparacion.txt", "sitio/programas/pedir.sh"),
            **_rellenar("u5-e1", cambios, "web.conf", "sitio/web/index.html")}


def u5_e1(usuario: str) -> Mapping[str, str]:
    cambios = u5_e1_cambios(_azar(usuario, "u5-e1"))
    return {**_copiar("u5-e1", ".gitattributes"), **u5_e1_web(cambios), **_equipos(atacante=None),
            **_rellenar("u5-e1", cambios, "docker-compose.yml", "LEEME.md", "explotar.py")}


GUIONES = {"tar": ("copiar.sh", "Guarda una copia de las historias."), "find": ("limpiar.sh", "Borra las copias de más de 30 días.")}
CAMINOS = ("sudo", "suid", "tarea")


def u5_e2_servidor(azar: random.Random) -> dict:
    """Un servidor con tres fallos de permisos, cada uno suficiente para llegar a administrador."""
    sudo = azar.choice(tuple(GUIONES))
    return {"sudo": sudo, "suid": azar.choice([x for x in ("env", "find", "timeout", "nice") if x != sudo]), "abierto": azar.choice(("fichero", "carpeta")),
            "carpeta": azar.choice(("tareas", "informes", "mantenimiento", "hospital")), "prueba": _prueba(azar), "fallos": list(CAMINOS)}


def u5_e2(usuario: str) -> Mapping[str, str]:
    servidor = u5_e2_servidor(_azar(usuario, "u5-e2"))
    guion, para = GUIONES[servidor["sudo"]]
    return {**_copiar("u5-e2", ".gitattributes", "docker-compose.yml", "escalar.sh", "arreglar.sh"),
            **_rellenar("u5-e2", {"GUION": guion, "PARA": para}, "LEEME.md"), **_equipo("permisos", servidor)}
# --- U6 · Defensa y auditoría final ---------------------------------------------------------------

# Lo que puede haber en cada sitio, según la gravedad de que alguien lo lea.
CONTENIDOS = {
    "alta": (("Pacientes ingresados", "Adela Ruiz, habitacion 204", "Tomas Gil, habitacion 311"), ("Pruebas pendientes de pacientes", "Julia Mora, analitica", "Pedro Sanz, radiografia"),
             ("Claves de la aplicacion", "usuario: citas", "clave: Invierno-2026")),
    "media": (("Telefonos del personal", "Nuria, extension 4410", "Hugo, extension 4417"), ("Turnos del personal", "Nuria, lunes de noche", "Hugo, martes de tarde")),
    "baja": (("Estado del equipo", "Espacio usado: 41 %", "Ultimo arranque: domingo"), ("Programas instalados", "nginx 1.28", "redis 8.0")),
}


def u6_e1_red(azar: random.Random, prefijo: str) -> dict:
    """Tres equipos con un fallo cada uno, y el registro de la web, donde alguien ya ha usado el suyo."""
    equipos = ("web", "archivos", "datos")
    gravedad = dict(zip(equipos, azar.choice((("alta", "media", "baja"), ("media", "alta", "baja"), ("baja", "alta", "media"), ("media", "baja", "alta"), ("alta", "baja", "media"), ("alta", "alta", "media")))))
    pruebas = {e: f"valdesol-{azar.getrandbits(48):012x}" for e in equipos}
    textos = {e: azar.choice(CONTENIDOS[gravedad[e]]) for e in equipos}
    fallo_web = azar.choice(("listado-abierto", "gestion-abierta"))
    carpeta = azar.choice(("copias", "antiguo", "descargas", "temporal") if fallo_web == "listado-abierto" else ("gestion", "panel", "interno", "ajustes"))
    fichero = azar.choice(("volcado.txt", "copia.txt", "datos.txt"))
    numeros = azar.sample(range(5, 45), 3)
    intruso, curioso, *vecinos = (f"{prefijo}.{n}" for n in azar.sample(range(60, 190), 5))
    ruta = f"/{carpeta}/" + (fichero if fallo_web == "listado-abierto" else "")
    visitas = [(v, r, 200) for v in vecinos for r in ("/", "/horarios.html")] + [(curioso, r, 404) for r in ("/admin/", "/backup/", "/login", "/.env", "/copia.zip", "/wp-login.php")]
    visitas += [(f"{prefijo}.50", "/", 200)] + ([(f"{prefijo}.50", ruta, 200)] * 3 if fallo_web == "gestion-abierta" else [(curioso, f"/{carpeta}.zip", 404)])
    azar.shuffle(visitas)
    suyas = [(intruso, r, e) for r, e in (("/", 200), (f"/{carpeta}", 301), (f"/{carpeta}/", 200), (ruta, 200))]
    i = azar.randint(3, len(visitas) - 2)
    hora, registro = azar.randint(8, 18) * 3600, []
    for ip, r, estado in visitas[:i] + suyas + visitas[i:]:
        hora += azar.randint(5, 300)
        registro.append(f'{ip} - - [14/Dec/2026:{hora // 3600:02}:{hora // 60 % 60:02}:{hora % 60:02} +0000] "GET {r} HTTP/1.1" {estado} @BYTES@ "-" "Mozilla/5.0"')
    return {"numeros": dict(zip(equipos, numeros)), "gravedad": gravedad, "pruebas": pruebas, "fallo_web": fallo_web, "carpeta": carpeta, "fichero_web": fichero,
            "fichero_ftp": azar.choice(("LEEME.txt", "listado.txt", "notas.txt")), "clave_redis": azar.choice(("informe:diario", "resumen:semana", "copia:noche")),
            "clave_ftp": f"{azar.choice(PALABRAS_CLAVE)}-{azar.randint(1000, 9999)}", "intruso": intruso, "registro": registro,
            "contenidos": {e: "\n".join((*textos[e], pruebas[e])) + "\n" for e in equipos}}


def u6_e1_datos(red: dict) -> dict:
    """Lo que necesitan los equipos, sin las respuestas apuntadas."""
    return {k: red[k] for k in ("fallo_web", "carpeta", "fichero_web", "fichero_ftp", "clave_redis", "clave_ftp", "registro", "contenidos")}


def u6_e1(usuario: str) -> Mapping[str, str]:
    azar = _azar(usuario, "u6-e1")
    prefijo = prefijo_red(azar)
    red = u6_e1_red(azar, prefijo)
    cambios = {"PREFIJO": prefijo, "CLAVE_FTP": red["clave_ftp"], **{f"N_{e.upper()}": str(n) for e, n in red["numeros"].items()}}
    return {**_copiar("u6-e1", ".gitattributes", "hallazgos.json", "arreglar.sh"), **_rellenar("u6-e1", cambios, "docker-compose.yml", "LEEME.md"),
            **_equipos(auditor=None, oficinas=u6_e1_datos(red))}


def _json(datos: object) -> str:
    return json.dumps(datos, ensure_ascii=False, indent=2) + "\n"


ESCENARIOS: dict[str, Callable[[str], Mapping[str, str]]] = {"u1-e1": u1_e1, "u2-e1": u2_e1, "u3-e1": u3_e1, "u4-e1": u4_e1, "u4-e2": u4_e2, "u5-e1": u5_e1, "u5-e2": u5_e2, "u6-e1": u6_e1}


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
