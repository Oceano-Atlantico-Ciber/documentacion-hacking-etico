#!/usr/bin/env python3
"""Deja los ficheros de partida de un ejercicio del RA1 en tu repositorio de entregas.

Uso, desde cualquier carpeta de tu repositorio:

    py ../documentacion-hacking-etico/01-hacking-etico/preparar.py u1-e1     (Windows; en Linux o macOS, python3)

Escribe en ra1/<ejercicio>/ y no hace commits. Cada alumno tiene su propio escenario (direcciones, fechas,
datos, registros…), generado a partir de su usuario de GitHub, que se deduce del remoto origin
(entregas-<usuario>). Este mismo módulo es el que usan el corrector y pruebas.py para saber qué esperar, de
modo que no hay que tocarlo.
"""

from __future__ import annotations

import hashlib
import json
import random
import subprocess
import sys
from datetime import datetime, timedelta
from itertools import groupby
from pathlib import Path
from typing import Callable, Mapping

AQUI = Path(__file__).resolve().parent
RAIZ = "ra1"
UNIDADES = {
    "u1": "01-etica-y-alcance",
    "u2": "02-vulnerabilidades",
    "u3": "03-ataques",
    "u4": "04-monitorizacion",
}
EJERCICIOS = ("u1-e1", "u2-e1", "u2-e2", "u3-e1", "u4-e1", "u4-e2")


def etiqueta(ejercicio: str) -> str:
    return f"entrega-ra1-{ejercicio}"


def plantilla(ejercicio: str) -> Path:
    unidad, ej = ejercicio.split("-")
    return AQUI / UNIDADES[unidad] / "ejercicios" / "plantillas" / ej


def _semilla(usuario: str, ejercicio: str) -> int:
    return int.from_bytes(hashlib.sha256(f"{usuario.lower()}:ra1-{ejercicio}".encode()).digest()[:8], "big")


def huella(usuario: str, ejercicio: str) -> str:
    return hashlib.sha256(f"{usuario.lower()}:ra1-{ejercicio}".encode()).hexdigest()[:6]


def _azar(usuario: str, ejercicio: str) -> random.Random:
    return random.Random(_semilla(usuario, ejercicio))


def _leer(ejercicio: str, nombre: str) -> str:
    return (plantilla(ejercicio) / nombre).read_text(encoding="utf-8")


def _copiar(ejercicio: str, *nombres: str) -> dict[str, str]:
    return {n: _leer(ejercicio, n) for n in nombres}


def _api(carpeta: str) -> tuple[str, ...]:
    """Los ficheros de una API en Python dentro de su carpeta."""
    return tuple(f"{carpeta}/{n}" for n in ("main.py", "requirements.txt", "Dockerfile"))


# --- u1-e1 · Definir el alcance y comprobarlo con una API -----------------------------------------

def u1_e1_encargo(usuario: str) -> dict:
    r = _azar(usuario, "u1-e1")
    web = r.randrange(10, 240)
    red = r.randrange(10, 250)
    inicio = datetime(2027, 2, 1) + timedelta(days=r.randrange(0, 10))
    desde, hasta = r.choice((("20:00", "07:00"), ("21:00", "06:00"), ("22:00", "07:00")))
    return {
        "web": f"203.0.113.{web}", "citas": f"203.0.113.{web + 1}", "red": f"192.168.{red}.0/24",
        "radiografias": f"192.168.{red}.{r.randrange(200, 250)}", "otra": f"198.51.100.{r.randrange(1, 250)}",
        "inicio": inicio.strftime("%Y-%m-%d"), "fin": (inicio + timedelta(days=11)).strftime("%Y-%m-%d"),
        "desde": desde, "hasta": hasta,
    }


def u1_e1(usuario: str) -> Mapping[str, str]:
    e = u1_e1_encargo(usuario)
    inicio, fin = datetime.fromisoformat(e["inicio"]), datetime.fromisoformat(e["fin"])
    texto = {**e, "inicio_texto": f"{inicio.day} de febrero de 2027", "fin_texto": f"{fin.day} de febrero de 2027"}
    return {**_copiar("u1-e1", "alcance.json", "docker-compose.yml", *_api("api")),
            "LEEME.md": _leer("u1-e1", "LEEME.md").format(**texto)}


# --- u2-e2 · La API de citas ----------------------------------------------------------------------

PERSONAS = ("marta", "luis", "carmen", "jorge", "lucia", "pablo", "elena", "raul", "nuria", "ivan")
ESPECIALIDADES = ("cardiologia", "traumatologia", "pediatria", "dermatologia")


def u2_e2_datos(usuario: str, sal: str = "") -> dict:
    """Los datos de la API. Con otra sal cambian los textos privados, pero no los usuarios ni los números de cita:
    así el corrector repite las peticiones del alumno sobre datos que nadie ha visto."""
    r = _azar(usuario, "u2-e2")
    personas = [f"{n}{r.randrange(10, 99)}" for n in r.sample(PERSONAS, 5)]
    medicos = [{"id": i, "nombre": f"Dra. {n}", "especialidad": ESPECIALIDADES[i % 4], "precio": r.randrange(40, 200, 5)}
               for i, n in enumerate(("Soler", "Prieto", "Lozano", "Rey", "Campos", "Vega"), 1)]
    numeros = sorted(r.sample(range(100, 999), 12))
    privado = lambda que: hashlib.sha256(f"{usuario}:{sal}:{que}".encode()).hexdigest()[:12]  # noqa: E731
    citas = []
    for i, numero in enumerate(numeros):
        medico = r.choice(medicos)
        citas.append({"id": numero, "paciente": personas[i % 5], "medico": medico["id"], "precio": medico["precio"],
                      "fecha": f"2027-03-{r.randrange(1, 29):02}", "motivo": f"motivo-{privado(numero)}"})
    return {
        "pacientes": [{"usuario": x, "clave": f"clave-{privado(x)}" if i else f"salud{r.randrange(1000, 9999)}"}
                      for i, x in enumerate(personas)],  # el primero es la cuenta de prueba: su clave no cambia
        "medicos": medicos, "citas": citas,
        "historias_clinicas": [{"paciente": x, "texto": f"historia-{privado(x + '-historia')}"} for x in personas],
        "configuracion": {"clave_copias": f"copias-{privado('copias')}"},
    }


def u2_e2(usuario: str) -> Mapping[str, str]:
    d = u2_e2_datos(usuario)
    yo = d["pacientes"][0]
    citas = ", ".join(str(c["id"]) for c in d["citas"] if c["paciente"] == yo["usuario"])
    return {**_copiar("u2-e2", "hallazgos.json", "docker-compose.yml", *_api("citas")),
            "LEEME.md": _leer("u2-e2", "LEEME.md").format(**yo, citas=citas),
            "datos/datos.json": json.dumps(d, indent=2, ensure_ascii=False) + "\n"}


# --- u2-e1 · Dependencias con fallos conocidos ----------------------------------------------------

SOBRAN = ("sqlparse==0.4.3", "Mako==1.2.1", "certifi==2022.9.24", "urllib3==1.26.4", "waitress==2.1.1")


def u2_e1_sobran(usuario: str) -> list[str]:
    """Las dos dependencias de este alumno que la aplicación no usa."""
    return _azar(usuario, "u2-e1").sample(SOBRAN, 2)


def u2_e1_informe(semilla: str) -> tuple[dict, dict, list[dict]]:
    """Un informe de Trivy y un catálogo KEV inventados, y la lista en orden de urgencia de la que han salido."""
    r = random.Random(semilla)
    notas = sorted((r.randrange(40, 100) / 10 for _ in range(r.randrange(8, 16))), reverse=True)
    en_kev = sorted((r.randrange(40, 100) / 10 for _ in range(r.randrange(1, 4))), reverse=True)
    grupos = [(True, n) for n in en_kev] + [(False, n) for n in notas] + [(False, None)]
    cves = sorted(f"CVE-20{r.randrange(18, 27)}-{n}" for n in r.sample(range(1000, 9999), len(grupos)))
    r.shuffle(cves)
    lista = [{"cve": cve, "paquete": r.choice(("alfa", "beta", "gamma", "delta")), "version_instalada": f"1.{r.randrange(9)}.0",
              "version_corregida": r.choice((None, f"2.{r.randrange(9)}.1")), "nota_cvss": nota, "en_kev": kev}
             for cve, (kev, nota) in zip(cves, grupos)]
    lista = [x for _, g in groupby(lista, key=lambda x: (x["en_kev"], x["nota_cvss"])) for x in sorted(g, key=lambda x: x["cve"])]
    avisos = []
    for x in lista:
        v = {"VulnerabilityID": x["cve"], "PkgName": x["paquete"], "InstalledVersion": x["version_instalada"], "Severity": "HIGH"}
        if x["version_corregida"]:
            v["FixedVersion"] = x["version_corregida"]
        if x["nota_cvss"] is not None:
            otra = {"V3Score": round(max(x["nota_cvss"] - 1.5, 0.1), 1)}
            mas = {"V3Score": min(round(x["nota_cvss"] + 0.7, 1), 10.0)}
            v["CVSS"] = r.choice(({"ghsa": mas, "nvd": {"V3Score": x["nota_cvss"]}}, {"redhat": otra, "ghsa": {"V3Score": x["nota_cvss"]}},
                                  {"ghsa": {"V40Score": 5.1}, "nvd": {"V2Score": 9.9, "V3Score": x["nota_cvss"]}}))
        avisos.append(v)
    r.shuffle(avisos)
    corte = len(avisos) // 2
    trivy = {"SchemaVersion": 2, "Results": [
        {"Target": "requirements.txt", "Vulnerabilities": avisos[:corte]},
        {"Target": "Dockerfile", "Class": "config"},  # sin avisos, Trivy no pone la lista
        {"Target": "otro/requirements.txt", "Vulnerabilities": avisos[corte:] + avisos[:2]}]}  # con dos repetidos
    kev = [x["cve"] for x in lista if x["en_kev"]] + [f"CVE-2017-{r.randrange(1000, 9999)}" for _ in range(5)]
    r.shuffle(kev)
    return trivy, {"title": "KEV de ejemplo", "vulnerabilities": [{"cveID": c, "dateAdded": "2026-01-15"} for c in kev]}, lista


def u2_e1(usuario: str) -> Mapping[str, str]:
    trivy, kev, lista = u2_e1_informe(f"{usuario}:ejemplo")
    texto = lambda x: json.dumps(x, indent=2) + "\n"  # noqa: E731
    ficheros = _copiar("u2-e1", "priorizar.py", "docker-compose.yml", ".gitignore", *_api("miniaturas"))
    ficheros["miniaturas/requirements.txt"] = ficheros["miniaturas/requirements.txt"].format(sobran="\n".join(u2_e1_sobran(usuario)))
    return {**ficheros, "ejemplo/trivy.json": texto(trivy), "ejemplo/kev.json": texto(kev), "ejemplo/esperado.json": texto(lista)}


# --- u3-e1 · El detector --------------------------------------------------------------------------

EMPLEADOS = ("marta", "luis", "carmen", "jorge", "lucia", "pablo", "elena", "raul")
SOSPECHOSOS = ("administrador", "admin", "contabilidad", "soporte", "backup", "usuario", "test", "recepcion", "ventas",
               "almacen", "invitado", "oficina")
PUERTOS = (21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445, 993, 1433, 3306, 5432, 5900, 8080, 8443)
VARIANTES = ("fuerza_bruta", "password_spraying", "sin_exito", "normal")


def u3_e1_incidente(semilla: str, variante: str) -> tuple[dict, str]:
    """Lo que tiene que responder el detector y el registro.csv que lo cuenta.

    Todos los registros llevan ruido: empleados que se equivocan de contraseña, un equipo de Internet que escanea
    puertos y se va, y el alta de una cuenta y de un servicio por el informático de la empresa."""
    r = random.Random(semilla)
    fmt = "%Y-%m-%d %H:%M:%S"
    dia = datetime(2026, 11, 1) + timedelta(days=r.randrange(25))
    atacante, curioso = (f"{red}.{r.randrange(2, 250)}" for red in r.sample(("198.51.100", "203.0.113", "192.0.2"), 2))
    oficina = {e: f"10.0.0.{n}" for e, n in zip(EMPLEADOS, r.sample(range(10, 60), len(EMPLEADOS)))}
    eventos: list[tuple[datetime, str, int, str, str, str]] = []

    def anotar(t: datetime, origen: str, ident: int, ip: str, cuenta: str, mensaje: str) -> None:
        eventos.append((t, origen, ident, ip, cuenta, mensaje))

    def escanear(t: datetime, ip: str) -> None:
        for k, puerto in enumerate(r.sample(PUERTOS, 15)):
            anotar(t + timedelta(seconds=k), "Cortafuegos", 5152, ip, "", f"Paquete bloqueado al puerto {puerto}")

    def jornada(t: datetime, veces: int) -> None:
        for _ in range(veces):
            t += timedelta(minutes=r.randrange(5, 15), seconds=r.randrange(60))
            quien = r.choice(EMPLEADOS)
            if r.random() < 0.2:
                anotar(t - timedelta(seconds=20), "Seguridad", 4625, oficina[quien], quien, "Error de inicio de sesión: contraseña incorrecta (tipo 2)")
            anotar(t, "Seguridad", 4624, oficina[quien], quien, "Inicio de sesión correcto (tipo 2)")

    jornada(dia.replace(hour=8), 40)
    tecnico = r.choice(EMPLEADOS)
    alta = dia.replace(hour=11, minute=r.randrange(60))
    anotar(alta, "Seguridad", 4720, oficina[tecnico], tecnico, f"Se creó la cuenta de usuario becario{r.randrange(2, 99)}")
    anotar(alta + timedelta(minutes=9), "Sistema", 7045, "", tecnico, "Se instaló el servicio Impresora")
    escanear(dia.replace(hour=r.randrange(18, 23), minute=r.randrange(50)), curioso)

    esperado = {"tipo_ataque": None, "ip_atacante": None, "intentos_fallidos": 0, "fecha_primer_acceso": None, "cuenta_usada": None,
                "cuenta_creada": None, "servicio_instalado": None, "fecha_borrado_registro": None, "pasos": []}

    def paso(fase: str, t: datetime) -> None:
        esperado["pasos"].append({"fase": fase, "fecha_hora": t.strftime(fmt)})

    if variante != "normal":
        t = dia + timedelta(days=1, hours=1, minutes=r.randrange(20))
        escanear(t, atacante)
        paso("escaneo", t)
        anotar(t + timedelta(seconds=16), "Cortafuegos", 5156, atacante, "", "Conexión permitida al puerto 3389")
        spraying = variante == "password_spraying" or (variante == "sin_exito" and r.random() < 0.5)
        victima = r.choice([e for e in EMPLEADOS if e != tecnico])
        if spraying:  # pocas contraseñas para muchas cuentas
            cuentas = r.sample([*SOSPECHOSOS, *(e for e in EMPLEADOS if e != victima)], r.randrange(9, 13)) + [victima]
            intentos = [c for _ in range(r.randrange(2, 4)) for c in r.sample(cuentas, len(cuentas))]
        else:  # muchas contraseñas para una cuenta
            intentos = [victima] * r.randrange(18, 45)
        t += timedelta(minutes=r.randrange(10, 40))
        paso("obtener acceso", t)
        for cuenta in intentos:
            anotar(t, "Seguridad", 4625, atacante, cuenta, "Error de inicio de sesión: contraseña incorrecta (tipo 10)")
            t += timedelta(seconds=r.randrange(2, 9))
        esperado.update(tipo_ataque="password_spraying" if spraying else "fuerza_bruta", ip_atacante=atacante, intentos_fallidos=len(intentos))
        if variante != "sin_exito":
            anotar(t, "Seguridad", 4624, atacante, victima, "Inicio de sesión correcto (tipo 10, escritorio remoto)")
            acceso, creada, servicio = t, f"soporte{r.randrange(2, 99)}", r.choice(("AnyDesk", "TeamViewer", "RustDesk"))
            t += timedelta(minutes=r.randrange(3, 12))
            anotar(t, "Seguridad", 4720, atacante, victima, f"Se creó la cuenta de usuario {creada}")
            anotar(t + timedelta(seconds=30), "Seguridad", 4732, atacante, victima, f"Se agregó {creada} al grupo Administradores")
            paso("mantener el acceso", t)
            t += timedelta(minutes=r.randrange(5, 20))
            anotar(t, "Sistema", 7045, "", victima, f"Se instaló el servicio {servicio}")
            paso("mantener el acceso", t)
            t += timedelta(minutes=r.randrange(30, 90))
            anotar(t, "Seguridad", 1102, "", creada, "Se borró el registro de auditoría")
            paso("borrar huellas", t)
            esperado.update(fecha_primer_acceso=acceso.strftime(fmt), cuenta_usada=victima, cuenta_creada=creada,
                            servicio_instalado=servicio, fecha_borrado_registro=t.strftime(fmt))
    jornada((dia + timedelta(days=1)).replace(hour=8), 6)
    eventos.sort(key=lambda e: e[0])
    lineas = [f'{t:{fmt}},{origen},{ident},{ip},{cuenta},"{mensaje}"' for t, origen, ident, ip, cuenta, mensaje in eventos]
    return esperado, "\n".join(["Fecha,Origen,Id,Ip,Usuario,Mensaje", *lineas]) + "\n"


def u3_e1_propio(usuario: str) -> tuple[dict, str]:
    return u3_e1_incidente(f"{usuario.lower()}:u3-e1", VARIANTES[_semilla(usuario, "u3-e1") % 2])


def u3_e1(usuario: str) -> Mapping[str, str]:
    return {"registro.csv": u3_e1_propio(usuario)[1], **_copiar("u3-e1", "detector.py")}


# --- u4-e1 · Escribir una regla de Suricata -------------------------------------------------------

def u4_e1_ruta(usuario: str) -> str:
    """El directorio de copias olvidado en la web de este alumno."""
    return f"/copias-{huella(usuario, 'u4-e1')}/"


def u4_e1_web(usuario: str) -> Mapping[str, str]:
    ruta = u4_e1_ruta(usuario)
    return {"web/index.html": _leer("u4-e1", "web/index.html"),
            "web/admin/index.html": _leer("u4-e1", "web/admin/index.html"),
            "web/robots.txt": _leer("u4-e1", "web/robots.txt").replace("{ruta}", ruta),
            f"web{ruta}index.html": _leer("u4-e1", "web/copias/index.html").replace("{ruta}", ruta)}


def u4_e1(usuario: str) -> Mapping[str, str]:
    return {**_copiar("u4-e1", "docker-compose.yml", "resumir_alertas.py", "suricata/local.rules", ".gitignore"),
            **u4_e1_web(usuario), "salidas/.gitkeep": ""}


# --- u4-e2 · Elegir las herramientas de monitorización de un hospital -----------------------------
# Qué necesidad cubre cada herramienta y en qué fase ve algo solo lo sabe el corrector. Cada necesidad suma al
# presupuesto (euros al mes, horas a la semana): con uno holgado en dinero, o con uno holgado en horas.

NECESIDADES = {
    "equipos": ("Ochenta personas trabajan con portátiles que a veces salen del hospital, y hace un año un programa malicioso entró en uno.", (300, 1), (300, 1)),
    "registros": ("El seguro les pide guardar un año de registros de todos los sistemas en un solo sitio, para poder investigar aunque un atacante los borre del equipo.", (500, 8), (1900, 4)),
    "fallos": ("Quieren saber cada mes qué equipos y servidores tienen fallos conocidos sin parchear.", (100, 3), (3000, 1)),
    "nube": ("El correo y los documentos están en Microsoft 365, y quieren saber si alguien entra en una cuenta desde un sitio raro.", (0, 1), (0, 1)),
    "web": ("Su web de citas recibe intentos de inyección SQL, y quieren que se corten antes de que lleguen al servidor.", (250, 1), (250, 1)),
    "guardia": ("Si salta una alerta de madrugada, alguien tiene que atenderla. A esas horas no hay nadie de informática.", (3600, 1), (3600, 1)),
    "codigo": ("Un programador les mantiene una aplicación propia, y quieren revisar sus dependencias en cada cambio.", (50, 1), (50, 1)),
    "aparatos": ("En la red hay aparatos de radiografía en los que el fabricante no deja instalar nada, y quieren detectar ataques contra ellos.", (200, 5), (200, 5)),
}
ORGANIZACIONES = ("Hospital Valdesol", "Hospital Puente Alto", "Hospital Las Encinas", "Hospital Montealto", "Hospital Río Claro")


def u4_e2_empresa(usuario: str) -> dict:
    r = _azar(usuario, "u4-e2")
    necesidades = ["equipos", "registros", "fallos", *r.sample(sorted(set(NECESIDADES) - {"equipos", "registros", "fallos"}), 2)]
    r.shuffle(necesidades)
    presupuesto = r.choice((1, 2))
    euros, horas = (sum(x) for x in zip(*(NECESIDADES[n][presupuesto] for n in necesidades)))
    return {"nombre": r.choice(ORGANIZACIONES), "necesidades": necesidades, "euros": euros, "horas": horas}


def u4_e2(usuario: str) -> Mapping[str, str]:
    e = u4_e2_empresa(usuario)
    lista = "\n".join(f"- **N{i}.** {NECESIDADES[n][0]}" for i, n in enumerate(e["necesidades"], 1))
    return {**_copiar("u4-e2", "plan.json", "catalogo.json"),
            "LEEME.md": _leer("u4-e2", "LEEME.md").format(**{**e, "necesidades": lista})}


ESCENARIOS: dict[str, Callable[[str], Mapping[str, str]]] = {
    "u1-e1": u1_e1, "u2-e1": u2_e1, "u2-e2": u2_e2, "u3-e1": u3_e1, "u4-e1": u4_e1, "u4-e2": u4_e2,
}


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
