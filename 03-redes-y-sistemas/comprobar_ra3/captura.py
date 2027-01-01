"""El buscador de credenciales del alumno, ejecutado con capturas de prueba (unidad 4)."""

from __future__ import annotations

import json
from typing import Iterator

import preparar as p

from .base import Fallo
from .contenedores import docker
from .montaje import Montaje

CLAVES = ("protocolo", "ip_servidor", "usuario", "clave")


def comparar(texto: str, credenciales: list[dict]) -> Iterator[str]:
    try:
        tuyas = [tuple(c[k] for k in CLAVES) for c in json.loads(texto)]
        vistas = set(tuyas)
    except (ValueError, KeyError, TypeError) as e:
        raise Fallo(f"credenciales.json no tiene la forma del enunciado: {type(e).__name__}: {e}")
    bien = {tuple(c[k] for k in CLAVES) for c in credenciales}
    for protocolo in ("http", "ftp"):
        if n := sum(x[0] == protocolo for x in bien - vistas):
            yield f"falta{'n' if n > 1 else ''} {n} de «{protocolo}»"
    for x in sorted(vistas - bien, key=str)[:3]:
        casi = [b for b in bien if b[:3] == x[:3]]
        motivo = "la clave no es exactamente esa" if casi else "anonymous no cuenta" if x[2] == "anonymous" else "nadie ha enviado esa pareja a ese servidor"
        yield f"sobra usuario «{str(x[2])[:40]}» en {str(x[1])[:20]} ({str(x[0])[:10]}): {motivo}"
    if len(tuyas) != len(vistas):
        yield "hay hallazgos repetidos"


def buscador_mal(programa: str, casos: list[tuple[str, dict]]) -> Iterator[str]:
    with Montaje() as m:
        for donde, caso in casos:
            puesto = m.equipo("trafico", "none", "", datos={"conversaciones": caso["conversaciones"]}, listo="Captura lista.")
            m.copiar(puesto, "/practica/buscar_credenciales.py", programa)
            r = m.ejecutar(puesto, "python3", "buscar_credenciales.py", "captura.pcap", segundos=40, carpeta="/practica")
            if r.codigo == 124:
                yield f"{donde}: no termina en 40 segundos"
            elif r.codigo:
                yield f"{donde}: termina con un error: {r.motivo}"
            else:
                hecho = docker("exec", puesto, "cat", "/practica/credenciales.json")
                if hecho.codigo:
                    yield f"{donde}: no escribe credenciales.json"
                else:
                    yield from (f"{donde}: {x}" for x in comparar(hecho.salida, caso["credenciales"]))
