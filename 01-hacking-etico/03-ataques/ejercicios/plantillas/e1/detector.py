#!/usr/bin/env python3
"""Busca en un registro de eventos si alguien ha atacado el servidor y cuenta qué hizo.

    py detector.py registro.csv          (Windows; en Linux o macOS, python3)

Escribe un objeto JSON en la salida. Solo la biblioteca estándar de Python.
"""

import csv
import json
import sys


def analizar(eventos: list[dict[str, str]]) -> dict:
    # Completa. Cada evento es un diccionario con las columnas Fecha, Origen, Id, Ip, Usuario y Mensaje.
    return {
        "tipo_ataque": None,
        "ip_atacante": None,
        "intentos_fallidos": 0,
        "fecha_primer_acceso": None,
        "cuenta_usada": None,
        "cuenta_creada": None,
        "servicio_instalado": None,
        "fecha_borrado_registro": None,
        "pasos": [],
    }


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8", newline="") as f:
        print(json.dumps(analizar(list(csv.DictReader(f))), indent=2, ensure_ascii=False))
