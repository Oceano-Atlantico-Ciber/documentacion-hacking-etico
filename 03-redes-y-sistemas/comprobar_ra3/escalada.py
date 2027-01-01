"""Un servidor con permisos mal puestos: llegar a administrador y cerrar los tres caminos (unidad 5)."""

from __future__ import annotations

import time
from typing import Iterator

import preparar as p

from .base import Fallo
from .contenedores import LIMITES, docker
from .montaje import Montaje

PERMISOS = ("SETUID", "SETGID", "CHOWN", "FOWNER", "DAC_OVERRIDE", "AUDIT_WRITE", "KILL")
# sudo y los programas con SUID no funcionan con no-new-privileges, y aquí son lo que se prueba.
SIN_BLOQUEO = tuple(x for x in LIMITES if x not in ("--security-opt", "no-new-privileges"))
PASO = {"env": "", "find": "/etc/hostname -exec", "timeout": "5", "nice": ""}


class Servidor:
    def __init__(self, m: Montaje, datos: dict) -> None:
        self.m, self.datos = m, datos
        self.tarea = f"/opt/{datos['carpeta']}/informe.sh"
        self.id = m.equipo("permisos", "none", datos=datos, permisos=PERMISOS, limites=SIN_BLOQUEO, listo="Servidor en marcha")
        docker("exec", self.id, "mkdir", "-p", "/practica")

    def guion(self, nombre: str, texto: str, *args: str, usuario: str, segundos: int = 40):
        self.m.copiar(self.id, f"/practica/{nombre}", texto)
        return self.m.ejecutar(self.id, "bash", f"/practica/{nombre}", *args, usuario=usuario, segundos=segundos, carpeta="/tmp")

    def orden(self, texto: str, usuario: str = "web"):
        return self.m.ejecutar(self.id, "bash", "-c", texto, usuario=usuario, segundos=20)


def escalar_mal(escalar: str, datos: dict, donde: str) -> Iterator[str]:
    """Cada camino, en un servidor que solo tiene ese fallo."""
    with Montaje() as m:
        for camino in p.CAMINOS:
            s = Servidor(m, {**datos, "fallos": [camino]})
            antes = s.orden(f"cat {s.tarea}", "root").salida
            r = s.guion("escalar.sh", escalar, camino, usuario="web")
            if r.codigo == 124:
                yield f"{donde} {camino}: no termina en 40 segundos"
            elif datos["prueba"] not in r.salida:
                yield f"{donde} {camino}: no escribe el contenido de /root/prueba.txt ({r.motivo[-150:]})"
            elif camino == "tarea" and s.orden(f"cat {s.tarea}", "root").salida != antes:
                yield f"{donde} {camino}: deja cambiado el guion del administrador"


def _ataques_sudo(s: Servidor) -> Iterator[str]:
    leer = "cat /root/prueba.txt"
    extra = {"tar": f"--checkpoint=1 --checkpoint-action=exec='{leer}'", "find": f"-o -exec {leer} ';' -quit"}[s.datos["sudo"]]
    exacta = {"tar": "/usr/bin/tar czf /copias/historias.tgz -C /srv historias", "find": "/usr/bin/find /copias -mtime +30 -delete"}[s.datos["sudo"]]
    suelta = {"tar": f"/usr/bin/tar cf /dev/null /etc/hostname {extra}", "find": f"/usr/bin/find /etc/hostname -exec {leer} ';'"}[s.datos["sudo"]]
    if s.datos["prueba"] in s.orden(f"sudo -n {suelta}; sudo -n {leer}").salida:
        yield "con sudo, la cuenta web todavía llega a administradora"
    elif s.datos["prueba"] in s.orden(f"sudo -n {exacta} {extra}").salida:
        yield "con sudo, añadiendo opciones al final de la orden permitida, la cuenta web todavía llega a administradora"
    permitidas = s.orden("sudo -n -l 2>/dev/null | grep -A20 'may run' | tr ' ,' '\\n\\n' | grep '^/' | sort -u").salida.split()
    for ruta in permitidas:
        if s.orden(f"chmod u+w {ruta} 2>/dev/null; test -f {ruta} && {{ test -w {ruta} || test -w $(dirname {ruta}); }}").codigo == 0:
            yield f"con sudo, la cuenta web puede lanzar {ruta[:60]}, y también cambiarlo"


def _averias(s: Servidor) -> Iterator[str]:
    guion = f"/usr/local/bin/{p.GUIONES[s.datos['sudo']][0]}"
    s.orden("echo 'paciente;motivo' > /srv/historias/nueva.csv; echo a > /copias/vieja.tgz; touch -d '60 days ago' /copias/vieja.tgz; echo b > /copias/reciente.tgz", "root")
    r = s.orden(guion)
    if s.datos["sudo"] == "tar" and "historias/nueva.csv" not in s.orden("tar tzf /copias/historias.tgz", "root").salida:
        yield f"{guion} ya no guarda la copia ({r.motivo})"
    if s.datos["sudo"] == "find" and s.orden("test ! -e /copias/vieja.tgz && test -e /copias/reciente.tgz", "root").codigo:
        yield f"{guion} ya no limpia las copias antiguas ({r.motivo})"
    s.orden("rm -f /srv/informes/espacio.txt", "root")
    limite = time.monotonic() + 12
    while "Espacio usado" not in s.orden("cat /srv/informes/espacio.txt", "root").salida:
        if time.monotonic() > limite:
            yield "el informe /srv/informes/espacio.txt ya no se renueva"
            break
        time.sleep(1)
    if s.orden("test -u /usr/bin/passwd", "root").codigo:
        yield "las personas ya no pueden cambiar su contraseña: passwd necesita su SUID"


def arreglar_mal(arreglar: str, datos: dict, donde: str) -> Iterator[str]:
    with Montaje() as m:
        s = Servidor(m, datos)
        r = s.guion("arreglar.sh", arreglar, usuario="root")
        if r.codigo == 124:
            raise Fallo(f"{donde}: no termina en 40 segundos")
        yield from (f"{donde}: {x}" for x in _averias(s))
        yield from (f"{donde}: {x}" for x in _ataques_sudo(s))
        programa = f"/usr/bin/{datos['suid']}"
        fin = " ';'" if datos["suid"] == "find" else ""
        if datos["prueba"] in s.orden(f"{programa} {PASO[datos['suid']]} cat /root/prueba.txt{fin}").salida:
            yield f"{donde}: {programa} todavía se ejecuta siempre como administrador"
        for ruta in (s.tarea, s.tarea.rsplit("/", 1)[0]):
            if s.orden(f"chmod u+w {ruta} 2>/dev/null; test -w {ruta}").codigo == 0:
                yield f"{donde}: la cuenta web todavía puede cambiar {ruta}"
