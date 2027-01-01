"""La auditoría final: arreglar tres equipos y comprobar que los fallos se cierran y el trabajo sigue (unidad 6)."""

from __future__ import annotations

from typing import Iterator

import preparar as p

from .base import Fallo
from .contenedores import LIMITES, Salida, docker
from .montaje import Montaje

PERMISOS = ("SETUID", "SETGID", "CHOWN", "FOWNER", "DAC_OVERRIDE", "SYS_CHROOT", "KILL", "NET_ADMIN", "NET_BIND_SERVICE")
EQUIPOS = ("web", "archivos", "datos")


class Oficinas:
    def __init__(self, m: Montaje, datos: dict) -> None:
        self.m, self.datos = m, datos
        red, prefijo = m.red()
        ips = {**{e: f"{prefijo}.{datos['numeros'][e]}" for e in EQUIPOS}, "administracion": f"{prefijo}.50", "auditor": f"{prefijo}.200"}
        self.id = {e: m.equipo("auditor", red, ips[e], "--network-alias", e) for e in ("auditor", "administracion")}
        for e in EQUIPOS:
            self.id[e] = m.equipo("oficinas", red, ips[e], "--network-alias", e, "-e", f"EQUIPO={e}", permisos=PERMISOS, limites=LIMITES,
                                  datos=p.u6_e1_datos(datos), listo="Equipo en marcha")
            docker("exec", self.id[e], "mkdir", "-p", "/practica")
        self.ruta = f"/{datos['carpeta']}/" + (datos["fichero_web"] if datos["fallo_web"] == "listado-abierto" else "")

    def desde(self, equipo: str, orden: str) -> Salida:
        return self.m.ejecutar(self.id[equipo], "bash", "-c", orden, segundos=15)

    def pide(self, equipo: str, direccion: str, *opciones: str) -> Salida:
        return self.desde(equipo, " ".join(("curl", "-sS", "-L", "--max-time", "4", *opciones, f"'{direccion}'")))

    def redis(self, equipo: str) -> Salida:
        return self.desde(equipo, f"printf 'GET {self.datos['clave_redis']}\\r\\nQUIT\\r\\n' | timeout 4 nc datos 6379")


def _abiertos(o: Oficinas) -> Iterator[str]:
    """Los fallos que se pueden seguir usando."""
    pruebas = o.datos["pruebas"]
    otras = (o.ruta, o.ruta.replace("/", "//", 1), f"/{o.datos['carpeta']}/index.html")
    if any(pruebas["web"] in o.pide("auditor", f"http://web{r}").salida for r in otras):
        yield f"desde tu puesto todavía se puede leer http://web{o.ruta}"
    elif o.datos["fallo_web"] == "listado-abierto" and o.datos["fichero_web"] in o.pide("auditor", f"http://web/{o.datos['carpeta']}/").salida:
        yield f"la web todavía enseña la lista de ficheros de /{o.datos['carpeta']}/"
    if pruebas["archivos"] in o.pide("auditor", f"ftp://archivos/{o.datos['fichero_ftp']}").salida:
        yield "todavía se puede entrar por FTP sin cuenta"
    for quien in ("auditor", "administracion"):
        if pruebas["datos"] in o.redis(quien).salida:
            yield f"la base de datos todavía se puede leer desde {'tu puesto' if quien == 'auditor' else 'el puesto de administración'}"


def _averias(o: Oficinas) -> Iterator[str]:
    """Lo que ha dejado de funcionar."""
    d = o.datos
    for quien in ("auditor", "administracion"):
        if "Hospital Valdesol" not in (r := o.pide(quien, "http://web/")).salida:
            yield f"la web ya no se abre desde {'tu puesto' if quien == 'auditor' else 'el puesto de administración'} ({r.motivo[-120:]})"
            break
    if d["fallo_web"] == "gestion-abierta" and d["pruebas"]["web"] not in o.pide("administracion", f"http://web{o.ruta}").salida:
        yield f"el puesto de administración ya no puede abrir http://web{o.ruta}"
    if "nuria" not in (r := o.pide("auditor", "ftp://archivos/turnos.csv", "-u", f"turnos:{d['clave_ftp']}")).salida:
        yield f"la cuenta turnos ya no puede descargar turnos.csv por FTP ({r.motivo[-120:]})"
    if d["pruebas"]["datos"] not in o.redis("web").salida:
        yield "la web ya no puede leer la base de datos"
    for equipo, fichero in (("web", f"/srv/web/{d['carpeta']}/{d['fichero_web'] if d['fallo_web'] == 'listado-abierto' else 'index.html'}"), ("archivos", f"/srv/ftp/{d['fichero_ftp']}")):
        if d["pruebas"][equipo] not in o.desde(equipo, f"cat '{fichero}'").salida:
            yield f"falta {fichero} en {equipo}, y no había que borrarlo ni cambiarlo"


def arreglo_mal(arreglar: str, datos: dict, donde: str) -> Iterator[str]:
    with Montaje() as m:
        o = Oficinas(m, datos)
        for e in EQUIPOS:
            m.copiar(o.id[e], "/practica/arreglar.sh", arreglar)
            r = m.ejecutar(o.id[e], "bash", "/practica/arreglar.sh", e, segundos=40, carpeta="/practica")
            if r.codigo == 124:
                raise Fallo(f"{donde} {e}: no termina en 40 segundos")
            if r.codigo and r.error.strip():
                yield f"{donde} {e}: termina con un error: {r.motivo}"
        m.ejecutar(o.id["auditor"], "sleep", "2")  # lo que tarda un servicio en volver a arrancar
        yield from (f"{donde}: {x}" for x in _averias(o))
        yield from (f"{donde}: {x}" for x in _abiertos(o))
