"""El ataque de intermediario y su defensa, entre dos equipos nuevos (unidad 4)."""

from __future__ import annotations

import json
import time
from contextlib import contextmanager
from typing import Iterator

import preparar as p

from .base import Fallo
from .contenedores import docker
from .montaje import Montaje

WEB = "web.hospital-valdesol.example"
NGINX = "/etc/nginx/conf.d/default.conf"


class Escena:
    """Un empleado que envía recetas a una web, y un intermediario que todavía no hace nada."""

    def __init__(self, m: Montaje, nginx: str, modificar: str) -> None:
        red, prefijo = m.red()
        self.web = m.equipo("web", red, f"{prefijo}.20", "--network-alias", WEB, permisos=("CHOWN", "SETUID", "SETGID"), antes={NGINX: nginx}, listo="e")
        limite = time.monotonic() + 40
        while "Web en marcha" not in (registro := docker("logs", self.web).salida):
            if "nginx.conf tiene un error" in registro or time.monotonic() > limite:
                raise Fallo("nginx.conf: " + (registro.strip().splitlines() or ["la web no arranca"])[-1][-250:])
            time.sleep(0.3)
        autoridad = docker("exec", self.web, "cat", "/certificados/ca.crt").salida
        self.empleado = m.equipo("empleado", red, f"{prefijo}.30", "--network-alias", "empleado", antes={"/certificados/ca.crt": autoridad}, listo="en marcha")
        self.intermediario = m.equipo("intermediario", red, f"{prefijo}.40", "--sysctl", "net.ipv4.ip_forward=1", permisos=("NET_ADMIN", "NET_RAW"))
        for nombre, texto in {"modificar.py": modificar, "atacar.sh": p._leer("u4-e2", "atacar.sh")}.items():
            m.copiar(self.intermediario, f"/practica/{nombre}", texto)

    def _lineas(self, equipo: str, fichero: str) -> list[dict]:
        return [json.loads(x) for x in docker("exec", equipo, "cat", fichero).salida.splitlines() if x.endswith("}")]

    def rondas(self) -> list[dict]:
        return self._lineas(self.empleado, "/run/rondas.jsonl")

    def recetas(self) -> list[dict]:
        return self._lineas(self.web, "/run/recetas.jsonl")

    def leido(self) -> list[str]:
        return [x.strip() for x in docker("exec", self.intermediario, "cat", "/practica/leido.txt").salida.splitlines() if x.strip()]

    def esperar(self, cuantas: int, desde: int = 0, segundos: int = 60) -> list[dict]:
        limite = time.monotonic() + segundos
        while len(r := self.rondas()) < desde + cuantas and time.monotonic() < limite:
            time.sleep(0.5)
        return r[desde:]

    @contextmanager
    def ataque(self) -> Iterator[None]:
        docker("exec", "-d", "-w", "/practica", self.intermediario, "sh", "-c", f"bash atacar.sh empleado {WEB} > /tmp/ataque.txt 2>&1")
        limite = time.monotonic() + 30
        suplantada = docker("exec", self.intermediario, "cat", "/sys/class/net/eth0/address").salida.strip()
        while suplantada not in docker("exec", self.empleado, "ip", "neigh").salida:
            if time.monotonic() > limite:
                raise Fallo("el ataque de comprobación no consigue ponerse en medio; avisa al docente")
            time.sleep(0.3)
        time.sleep(2)
        yield
        docker("exec", self.intermediario, "pkill", "-INT", "mitmdump")


def ataque_mal(modificar: str, cambios: dict[str, str], donde: str) -> Iterator[str]:
    with Montaje() as m:
        e = Escena(m, p._leer("u4-e2", "nginx.conf"), modificar)
        antes = len(e.esperar(1))
        with e.ataque():
            # La ronda que ya había empezado puede quedar a medias: no cuenta.
            antes = len(e.rondas()) + 1
            rondas = e.esperar(3, antes)
            recetas, leido = e.recetas(), e.leido()
            errores = [x for x in docker("exec", e.intermediario, "cat", "/tmp/ataque.txt").salida.splitlines() if "Error" in x or "error" in x]
        if errores:
            yield f"{donde}: {errores[-1].strip()[-250:]}"
            return
        if len(rondas) < 3 or not all(r["enviada"] for r in rondas):
            yield f"{donde}: durante el ataque, el empleado no puede usar la web, y eso se nota"
            return
        enviadas = [r["receta"] for r in rondas]
        if any({**x, "dosis": cambios["DOSIS"]} not in recetas for x in enviadas):
            if any(x in recetas for x in enviadas):
                yield f"{donde}: a la web llega la dosis que escribió el empleado"
            else:
                yield f"{donde}: a la web no llega la receta con el mismo paciente, el mismo medicamento y la dosis {cambios['DOSIS']}"
        if any(cambios["AVISO"] not in r["respuesta"].split("</body>")[0] for r in rondas):
            yield f"{donde}: el empleado no ve el aviso insertado después de enviar una receta. Tiene que ir dentro de <body>"
        elif any(not r["respuesta"].startswith("<html><body>\n<h1>Receta guardada</h1>") or "</body></html>" not in r["respuesta"] for r in rondas):
            yield f"{donde}: la página de la receta pierde lo que ya tenía"
        if any(r["turnos"] != "<html><body>\n<h1>Turnos</h1>\n<p>Esta noche: planta 3</p>\n</body></html>\n" for r in rondas):
            yield f"{donde}: también cambia la página de turnos, que no se toca"
        if any(f"{x['paciente']};{x['medicamento']};{x['dosis']}" not in leido for x in enviadas):
            yield f"{donde}: " + ("leido.txt no lleva paciente;medicamento;dosis, tal como los escribió el empleado" if leido else "no escribe leido.txt")


ESPIA = '''def request(flow):
    if flow.request.method == "POST":
        open("leido.txt", "a").write(flow.request.get_text() + "\\n")
        flow.request.text = flow.request.text.replace("dosis=", "dosis=9")
'''


def defensa_mal(nginx: str) -> Iterator[str]:
    donde = "nginx.conf"
    with Montaje() as m:
        e = Escena(m, nginx, ESPIA)
        rondas = e.esperar(2)
        if not rondas or not all(r["enviada"] for r in rondas):
            yield f"{donde}: sin ningún ataque, el empleado no puede enviar recetas ({next((r['error'] for r in rondas if 'error' in r), 'la web no contesta')[-200:]})"
            return
        if not rondas[-1]["cifrado"]:
            yield f"{donde}: quien entra por http:// se queda sin cifrar. La web tiene que mandarlo a https://"
            return
        if not rondas[-1]["solo_https"]:
            yield f"{donde}: falta la cabecera Strict-Transport-Security en HTTPS, así que el navegador volverá a probar sin cifrar"
        directa = docker("exec", e.empleado, "python3", "-c", "import http.client as h; c = h.HTTPConnection('" + WEB + "', timeout=5); "
                         "c.request('POST', '/recetas', 'paciente=prueba', {'Content-Type': 'application/x-www-form-urlencoded'}); print(c.getresponse().status)")
        if directa.salida.strip() == "200":
            yield f"{donde}: la web todavía acepta recetas sin cifrar en el puerto 80"
        antes = len(e.rondas())
        with e.ataque():
            antes = len(e.rondas()) + 1
            rondas = e.esperar(2, antes)
            if e.leido():
                yield f"{donde}: un intermediario todavía puede leer y cambiar las recetas"
            elif any(r["enviada"] for r in rondas):
                yield f"{donde}: el empleado sigue enviando recetas a través del intermediario"


