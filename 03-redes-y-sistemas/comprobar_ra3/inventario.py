"""El programa de inventario del alumno, ejecutado en una red de prueba (unidad 3)."""

from __future__ import annotations

import json
import random
from typing import Iterator

import preparar as p

from .base import Fallo
from .contenedores import docker
from .montaje import Montaje

SEGUNDOS = 180


def esperado(red: dict) -> dict[str, dict[int, dict]]:
    """Por cada equipo permitido, sus servicios por puerto."""
    return {e["direccion_ip"]: {s["puerto"]: {"programa": s["programa"], "version": s["version"],
                                              "vulnerabilidades": {i for i, programa, v in p.AVISOS if programa == s["programa"] and s["version"] in v}}
                                for s in e["servicios"]}
            for e in red["equipos"] if e["direccion_ip"] in red["permitidos"]}


def _inventario(texto: str) -> tuple[dict[str, dict[int, dict]], set[str]]:
    try:
        datos = json.loads(texto)
        equipos = {e["direccion_ip"]: {int(s["puerto"]): {"programa": s["programa"], "version": s["version"], "vulnerabilidades": set(s["vulnerabilidades"])}
                                       for s in e["servicios"]} for e in datos["equipos"]}
        if not all(type(s["puerto"]) is int for e in datos["equipos"] for s in e["servicios"]):
            raise Fallo('inventario.json: «puerto» tiene que ser un número (21), no un texto ("21")')
        return equipos, set(datos["cuentas"])
    except (ValueError, KeyError, TypeError) as e:
        raise Fallo(f"inventario.json no tiene la forma del enunciado: {type(e).__name__}: {e}")


def _cuantos(n: int, uno: str, varios: str) -> str:
    return f"falta 1 {uno}" if n == 1 else f"faltan {n} {varios}"


def comparar(texto: str, red: dict) -> Iterator[str]:
    equipos, cuentas = _inventario(texto)
    bien = esperado(red)
    if n := len(bien.keys() - equipos.keys()):
        yield _cuantos(n, "equipo", "equipos")
    for ip in sorted(equipos.keys() - bien.keys())[:3]:
        yield f"sobra el equipo {ip}, que " + ("no está permitido" if ip in red["no_permitidas"] else "no existe o no está en el alcance")
    for ip in sorted(equipos.keys() & bien.keys()):
        suyos, tuyos = bien[ip], equipos[ip]
        if n := len(suyos.keys() - tuyos.keys()):
            alto = all(x in p.PUERTOS_ALTOS for x in suyos.keys() - tuyos.keys())
            yield f"{ip}: {_cuantos(n, 'servicio', 'servicios')}" + (". Sin más opciones, nmap solo mira los mil puertos más usados" if alto else "")
        for puerto in sorted(tuyos.keys() - suyos.keys())[:3]:
            yield f"{ip}: el puerto {puerto} no está abierto"
        for puerto in sorted(tuyos.keys() & suyos.keys()):
            for clave, nombre in (("programa", "el programa"), ("version", "la versión")):
                if tuyos[puerto][clave] != suyos[puerto][clave]:
                    yield f"{ip}, puerto {puerto}: {nombre} no es lo que dice nmap (tienes «{str(tuyos[puerto][clave])[:60]}»)"
            tuyas, suyas = tuyos[puerto]["vulnerabilidades"], suyos[puerto]["vulnerabilidades"]
            if n := len(suyas - tuyas):
                yield f"{ip}, puerto {puerto}: {_cuantos(n, 'vulnerabilidad', 'vulnerabilidades')} de avisos.json"
            for x in sorted(map(str, tuyas - suyas))[:2]:
                yield f"{ip}, puerto {puerto}: {x[:40]} no afecta a esa versión de ese programa"
    if n := len(set(red["cuentas"]) - cuentas):
        yield _cuantos(n, "cuenta", "cuentas")
    for x in sorted(map(str, cuentas - set(red["cuentas"])))[:3]:
        yield f"la cuenta «{x[:40]}» no existe"


def inventario_mal(programa: str, azar: random.Random, donde: str) -> Iterator[str]:
    with Montaje() as m:
        red, prefijo = m.red()
        datos = p.u3_e1_red(azar, prefijo)
        equipos = m.equipo("red", red, f"{prefijo}.201", "--pids-limit", "1024", permisos=("NET_ADMIN", "NET_RAW"), datos=datos, listo="en marcha")
        auditor = m.equipo("auditor", red, f"{prefijo}.200", permisos=("NET_RAW",))
        for nombre, texto in {**p.u3_e1_ficheros(datos, prefijo), "inventariar.py": programa}.items():
            m.copiar(auditor, f"/practica/{nombre}", texto)
        r = m.ejecutar(auditor, "python3", "inventariar.py", segundos=SEGUNDOS, carpeta="/practica")
        for ip in docker("exec", equipos, "cat", "/run/tocados").salida.split():
            yield f"{donde}: tu programa ha tocado {ip}, que " + ("está en ips_excluidas" if ip in datos["ips_excluidas"] else "no está en ips_permitidas")
        if r.codigo == 124:
            yield f"{donde}: no termina en {SEGUNDOS // 60} minutos"
        elif r.codigo:
            yield f"{donde}: termina con un error: {r.motivo}"
        else:
            hecho = docker("exec", auditor, "cat", "/practica/inventario.json")
            if hecho.codigo:
                yield f"{donde}: no escribe inventario.json"
            else:
                yield from (f"{donde}: {x}" for x in comparar(hecho.salida, datos))
