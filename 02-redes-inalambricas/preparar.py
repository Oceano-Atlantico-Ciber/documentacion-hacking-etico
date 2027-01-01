#!/usr/bin/env python3
"""Deja los ficheros de partida de un ejercicio del RA2 en tu repositorio de entregas.

Uso, desde cualquier carpeta de tu repositorio:

    py ../documentacion-hacking-etico/02-redes-inalambricas/preparar.py u1-e1     (Windows; en Linux o macOS, python3)

Escribe en ra2/<ejercicio>/ y no hace commits. Cada alumno tiene sus propias redes, generadas a partir de su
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
RAIZ = "ra2"
UNIDADES = {"u1": "01-como-funciona-una-wifi", "u2": "02-atacar-y-proteger-una-wifi", "u3": "03-detectar-ataques", "u4": "04-otras-redes-e-informe"}
EJERCICIOS = ("u1-e1", "u2-e1", "u3-e1", "u4-e1")
LABORATORIO = AQUI / "laboratorio"  # la Wi-Fi simulada, común a todas las prácticas


def etiqueta(ejercicio: str) -> str:
    return f"entrega-ra2-{ejercicio}"


def plantilla(ejercicio: str) -> Path:
    unidad, ej = ejercicio.split("-")
    return AQUI / UNIDADES[unidad] / "ejercicios" / "plantillas" / ej


def _azar(usuario: str, ejercicio: str) -> random.Random:
    resumen = hashlib.sha256(f"{usuario.lower()}:ra2-{ejercicio}".encode()).digest()
    return random.Random(int.from_bytes(resumen[:8], "big"))


def _leer(ejercicio: str, nombre: str) -> str:
    return (plantilla(ejercicio) / nombre).read_text(encoding="utf-8")


def _copiar(ejercicio: str, *nombres: str) -> dict[str, str]:
    return {n: _leer(ejercicio, n) for n in nombres}


def _laboratorio(redes: list[dict]) -> dict[str, str]:
    ficheros = {f"laboratorio/{f.name}": f.read_text(encoding="utf-8") for f in (LABORATORIO / "Dockerfile", *sorted(LABORATORIO.glob("*.py")))}
    return {**ficheros, "laboratorio/redes.dat": base64.b64encode(json.dumps(redes).encode()).decode() + "\n"}


def _mac(azar: random.Random, inicio: str) -> str:
    return ":".join([inicio] + [f"{azar.randrange(256):02x}" for _ in range(5)])


# --- U1 · Cómo funciona una Wi-Fi -----------------------------------------------------------------

CERRADAS = ("PERSONAL", "EQUIPOS", "URGENCIAS", "LABORATORIO", "FARMACIA", "ADMINISTRACION")
VECINOS = ("CAFETERIA-LUNA", "TALLER-RIOS", "FAMILIA-SOTO", "GIMNASIO-NORTE", "HOTEL-MIRADOR", "PISO-3B")


def u1_e1_redes(usuario: str) -> list[dict]:
    """Las redes que se oyen: dos del hospital con contraseña, la de invitados y dos de vecinos."""
    azar = _azar(usuario, "u1-e1")
    mac = lambda inicio: _mac(azar, inicio)  # noqa: E731
    nombres = [f"HVALDESOL-{n}" for n in (*azar.sample(CERRADAS, 2), "INVITADOS")] + azar.sample(VECINOS, 2)
    clientes = azar.sample((0, 1, 2), 2) + [azar.randint(1, 2), 1, 0]
    redes = [{"nombre": n, "bssid": mac("02"), "canal": canal, "en_alcance": n.startswith("HVALDESOL-"),
              "abierta": n.endswith("INVITADOS"), "macs_clientes": [mac("06") for _ in range(cuantos)]}
             for n, canal, cuantos in zip(nombres, azar.sample(range(1, 12), 5), clientes)]
    azar.shuffle(redes)
    return redes


def u1_e1(usuario: str) -> Mapping[str, str]:
    redes = u1_e1_redes(usuario)
    nombres = "\n".join(f"- `{n}`" for n in sorted(r["nombre"] for r in redes if r["en_alcance"]))
    return {
        **_copiar("u1-e1", ".gitattributes", "docker-compose.yml", "modo_tarjeta.sh", "inventario.json"),
        **_laboratorio(redes),
        "LEEME.md": _leer("u1-e1", "LEEME.md").format(nombres=nombres),
    }


# --- U2 · Atacar y proteger una Wi-Fi -------------------------------------------------------------

PALABRAS = ("hospital", "valdesol", "farmacia", "urgencias", "enfermeria", "medicina", "quirofano", "planta", "pediatria",
            "laboratorio", "bienvenido", "password", "contrasena", "administrador", "wireless", "internet", "primavera",
            "verano", "otono", "invierno", "madrid", "barcelona", "sevilla", "valencia", "futbol", "princesa", "chocolate",
            "mariposa", "estrella", "guitarra")
FINALES = ("123", "1234", "12345", "2020", "2021", "2022", "2023", "2024", "2025", "2026", "2027", "01", "007", "99", "!",
           "123!", "2025!", "2026!", "wifi", "_wifi", "000", "321", "abc", "1")


def u2_e1_diccionario(usuario: str) -> list[str]:
    """Contraseñas que usa la gente: una palabra, a veces con mayúscula, y un final corriente. WPA pide 8 o más."""
    claves = [p + f for palabra in PALABRAS for p in (palabra, palabra.capitalize()) for f in FINALES if len(p + f) >= 8]
    _azar(usuario, "u2-e1-diccionario").shuffle(claves)
    return claves


def u2_e1_redes(usuario: str) -> list[dict]:
    """La red del hospital que se ataca, con una clave del diccionario, y la de un vecino."""
    azar = _azar(usuario, "u2-e1")
    diccionario = u2_e1_diccionario(usuario)
    canales = azar.sample(range(1, 12), 2)
    codigo = "-".join("".join(azar.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=4)) for _ in range(3))
    red = lambda nombre, canal, clientes: {"nombre": nombre, "bssid": _mac(azar, "02"), "canal": canal, "abierta": False,  # noqa: E731
                                           "macs_clientes": [_mac(azar, "06") for _ in range(clientes)]}
    hospital = {**red(f"HVALDESOL-{azar.choice(CERRADAS)}", canales[0], 2), "clave": diccionario[azar.randrange(len(diccionario) // 2, len(diccionario))],
                "intranet": {"prefijo": f"10.{azar.randrange(20, 250)}.{azar.randrange(1, 250)}", "codigo": codigo}}
    return [hospital, red(azar.choice(VECINOS), canales[1], 1)]


def u2_e1(usuario: str) -> Mapping[str, str]:
    redes = u2_e1_redes(usuario)
    datos = {k: redes[0][k] for k in ("nombre", "canal")}
    return {
        **_copiar("u2-e1", ".gitattributes", ".gitignore", "docker-compose.yml", "acceso.json"),
        **_laboratorio(redes),
        **{n: _leer("u2-e1", n).format(**datos) for n in ("LEEME.md", "hostapd.conf")},
        "diccionario.txt": "\n".join(u2_e1_diccionario(usuario)) + "\n",
    }


# --- U3 · Detectar ataques ------------------------------------------------------------------------

LIMITE, VENTANA = 10, 10  # desautenticaciones y segundos: las del enunciado


def u3_e1_noche(azar: random.Random) -> tuple[list[dict], list[dict]]:
    """Lo que oye un sensor en diez minutos y los puntos de acceso autorizados. Hay ataques y cosas normales que se les parecen."""
    nombres = [f"HVALDESOL-{n}" for n in azar.sample(CERRADAS, 3)]
    ap = lambda nombre, canal=None: {"nombre": nombre, "bssid": _mac(azar, "02"), "canal": canal or azar.randint(1, 11)}  # noqa: E731
    propios = [ap(n) for n in (*nombres, nombres[0])]  # la primera red tiene dos puntos de acceso
    vecinos = [ap(n) for n in azar.sample(VECINOS, 2)]
    copiado = azar.choice(propios[1:3])
    falsos = [ap(nombres[0]), {**copiado, "canal": azar.choice([c for c in range(1, 12) if c != copiado["canal"]])}]
    tramas = []
    for a in propios + vecinos + falsos:
        desde = azar.uniform(60, 400) if a in falsos else azar.uniform(0, 4)
        while desde < 600:
            tramas.append({"segundo": round(desde, 3), "tipo": "baliza", **{k: a[k] for k in ("bssid", "nombre", "canal")}})
            desde += azar.uniform(14, 16)

    def desconectar(bssid: str, desde: float, cuantas: int, dura: float) -> None:
        """La primera y la última, separadas justo por lo que dura; el resto, al azar en medio."""
        for s in (0.0, dura, *(azar.uniform(0, dura) for _ in range(cuantas - 2))):
            tramas.append({"segundo": round(desde + s, 3), "tipo": "desautenticacion", "bssid": bssid, "origen": bssid,
                           "destino": "ff:ff:ff:ff:ff:ff"})

    atacado, tranquilo, lento, vecino = propios[0], propios[1], propios[2], vecinos[0]
    desconectar(tranquilo["bssid"], azar.randrange(20, 90), LIMITE - 1, 6)   # una menos que el límite
    for i in range(14):                                                     # muchas, pero repartidas
        desconectar(lento["bssid"], 100 + i * 30 + azar.randrange(8), 2, 1)
    desconectar(atacado["bssid"], azar.randrange(30, 120), 3, 2)            # unas pocas antes del ataque
    desconectar(atacado["bssid"], azar.randrange(200, 500), azar.randrange(40, 90), azar.randrange(4, 9))
    desconectar(vecino["bssid"], azar.randrange(200, 500), LIMITE, VENTANA)  # el límite justo, y en una red que no es del hospital
    return sorted(tramas, key=lambda t: t["segundo"]), propios


def u3_e1_alertas(tramas: list[dict], autorizados: list[dict]) -> list[dict]:
    """Las alertas que tienen que salir."""
    alertas, por_bssid = [], {}
    for t in tramas:
        if t["tipo"] == "desautenticacion":
            por_bssid.setdefault(t["bssid"], []).append(t["segundo"])
    for bssid, ss in por_bssid.items():
        for i in range(LIMITE - 1, len(ss)):
            if round(ss[i] - ss[i - LIMITE + 1], 3) <= VENTANA:
                alertas.append({"tipo": "desconexion_masiva", "bssid": bssid, "segundo": ss[i]})
                break
    buenos, nombres = {(a["nombre"], a["bssid"], a["canal"]) for a in autorizados}, {a["nombre"] for a in autorizados}
    vistos = {(t["nombre"], t["bssid"], t["canal"]) for t in tramas if t["tipo"] == "baliza"}
    return alertas + [{"tipo": "punto_acceso_falso", "nombre": n, "bssid": b, "canal": c}
                      for n, b, c in sorted(vistos - buenos) if n in nombres]


def u3_e1(usuario: str) -> Mapping[str, str]:
    tramas, autorizados = u3_e1_noche(_azar(usuario, "u3-e1"))
    azar = _azar(usuario, "u3-e1-directo")
    buena = autorizados[0]
    # En directo: esa red con dos clientes, un punto de acceso falso que la imita y un vecino.
    redes = [{**buena, "abierta": False, "macs_clientes": [_mac(azar, "06") for _ in range(2)]},
             {**buena, "bssid": _mac(azar, "02"), "canal": buena["canal"] % 11 + 1, "abierta": True, "macs_clientes": []},
             {"nombre": azar.choice(VECINOS), "bssid": _mac(azar, "02"), "canal": azar.randint(1, 11), "abierta": False, "macs_clientes": []}]
    return {
        **_copiar("u3-e1", ".gitattributes", ".gitignore", "docker-compose.yml", "detector.py"),
        **_laboratorio(redes),
        "LEEME.md": _leer("u3-e1", "LEEME.md").format(nombre=buena["nombre"]),
        "noche.jsonl": "".join(json.dumps(t) + "\n" for t in tramas),
        "autorizados.json": json.dumps({"puntos_acceso": autorizados}, indent=2) + "\n",
    }


# --- U4 · Otras redes e informe -------------------------------------------------------------------

# Cada sistema: qué es, la línea que demuestra el fallo, la misma línea cuando está bien, el fallo y su medida,
# y lo que puede pasar, según el impacto.
SISTEMAS = {
    "wifi-de-consultas": ("Red Wi-Fi de los ordenadores de consulta",
        "Prueba de contraseña: encontrada con un diccionario en 40 segundos", "Prueba de contraseña: la red solo acepta WPA3, la captura no sirve",
        "contrasena_wifi_debil", "contrasena_larga_y_wpa3",
        {"alto": "se pueden abrir historias clínicas", "medio": "se puede dejar sin servicio la cita previa"}),
    "pulsometros": ("Pulsómetros Bluetooth de las habitaciones",
        "Emparejamiento: acepta un móvil desconocido sin pedir nada", "Emparejamiento: pide el código de seis cifras de la pantalla",
        "emparejamiento_sin_comprobar", "pedir_codigo_al_emparejar",
        {"alto": "se puede cambiar el pulso que ve enfermería", "bajo": "se puede apagar la luz de la pantalla"}),
    "tarjetas-de-acceso": ("Tarjetas sin contacto para abrir puertas",
        "Lectura: la tarjeta manda siempre el mismo número y la puerta no comprueba nada más", "Lectura: la puerta pide a la tarjeta que responda con su clave, distinta cada vez",
        "identificador_clonable", "tarjetas_con_cifrado",
        {"alto": "se puede entrar en el archivo de historias clínicas", "medio": "se puede entrar en el almacén de limpieza, que está cerrado"}),
    "barrera-del-aparcamiento": ("Mando a distancia de la barrera",
        "Dos pulsaciones seguidas: la señal es idéntica, y al repetirla se abre", "Dos pulsaciones seguidas: la señal cambia, y al repetirla no se abre",
        "orden_repetible", "mando_con_codigo_variable",
        {"medio": "se puede entrar en un aparcamiento cerrado", "bajo": "se puede aparcar en una plaza reservada"}),
    "sensores-de-temperatura": ("Sensores Zigbee",
        "Unión de un sensor nuevo: con la clave de fábrica, que es pública, se ha leído la clave de la red", "Unión de un sensor nuevo: usa su propio código de instalación, y la clave de la red no se puede leer",
        "clave_de_fabrica", "clave_propia_por_aparato",
        {"alto": "se puede falsear la temperatura de la nevera de vacunas", "bajo": "se puede cambiar la temperatura que enseña la cafetería del personal"}),
    "teclados-de-recepcion": ("Teclados inalámbricos",
        "Escucha de la radio: se lee lo que se teclea", "Escucha de la radio: solo se oyen datos cifrados",
        "pulsaciones_sin_cifrar", "teclados_cifrados",
        {"alto": "se pueden leer los datos de los pacientes que se registran", "bajo": "se puede leer el menú del día que se escribe para la pantalla"}),
    "buscapersonas": ("Buscapersonas del personal",
        "Escucha de la radio: los avisos se leen tal cual", "Escucha de la radio: los avisos van cifrados",
        "mensajes_sin_cifrar", "avisos_sin_datos_o_cifrados",
        {"alto": "los avisos llevan el nombre y el diagnóstico del paciente", "bajo": "los avisos solo dicen que ha llegado un paquete"}),
}
LUGARES = {"alta": ("la acera de enfrente", "la parada de autobús de la calle"), "media": ("la sala de espera", "el vestíbulo de entrada"),
           "baja": ("el pasillo de quirófanos, solo para personal", "el cuarto de instalaciones, solo para personal")}
RIESGO = {("alta", "bajo"): "medio", ("alta", "medio"): "alto", ("alta", "alto"): "alto",
          ("media", "bajo"): "bajo", ("media", "medio"): "medio", ("media", "alto"): "alto",
          ("baja", "bajo"): "bajo", ("baja", "medio"): "bajo", ("baja", "alto"): "medio"}


def u4_e1_sistemas(usuario: str) -> list[dict]:
    """Siete sistemas: cuatro con un fallo, dos que están bien y uno, también con un fallo, que no es del hospital."""
    azar = _azar(usuario, "u4-e1")
    while True:
        nombres = azar.sample(list(SISTEMAS), len(SISTEMAS))
        sistemas = []
        for i, nombre in enumerate(nombres):
            que, falla, bien, vulnerabilidad, medida, consecuencias = SISTEMAS[nombre]
            probabilidad, impacto = azar.choice(list(LUGARES)), azar.choice(list(consecuencias))
            sistemas.append({"sistema": nombre, "que": que, "vulnerable": i not in (4, 5), "en_alcance": i != 6,
                             "evidencia": bien if i in (4, 5) else falla, "lugar": azar.choice(LUGARES[probabilidad]),
                             "consecuencia": consecuencias[impacto], "vulnerabilidad": vulnerabilidad, "medida": medida,
                             "probabilidad": probabilidad, "impacto": impacto, "riesgo": RIESGO[probabilidad, impacto]})
        if {s["riesgo"] for s in sistemas[:4]} == {"alto", "medio", "bajo"}:  # que haya algo que ordenar
            return sorted(sistemas, key=lambda s: s["sistema"])


def u4_e1_evidencia(s: dict) -> str:
    dueno = "Hospital Valdesol" if s["en_alcance"] else "Clínica dental Sonrisas, en el edificio de al lado"
    si = "Si alguien lo ataca" if s["vulnerable"] else "Si alguien consiguiera atacarlo"
    return (f"Sistema: {s['que']}\nDueño: {dueno}\nHasta dónde llega la señal: se recibe desde {s['lugar']}\n"
            f"{s['evidencia']}\n{si}: {s['consecuencia']}\n")


def u4_e1(usuario: str) -> Mapping[str, str]:
    sistemas = u4_e1_sistemas(usuario)
    return {
        **_copiar("u4-e1", ".gitattributes", ".gitignore", "informe.json", "catalogo.json", "ver_informe.py"),
        "LEEME.md": _leer("u4-e1", "LEEME.md").format(alcance="\n".join(f"- `{s['sistema']}`" for s in sistemas if s["en_alcance"])),
        **{f"evidencias/{s['sistema']}.txt": u4_e1_evidencia(s) for s in sistemas},
    }


ESCENARIOS: dict[str, Callable[[str], Mapping[str, str]]] = {"u1-e1": u1_e1, "u2-e1": u2_e1, "u3-e1": u3_e1, "u4-e1": u4_e1}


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
