#!/usr/bin/env python3
"""Ordena los avisos de Trivy por urgencia, cruzándolos con el catálogo CISA KEV.

    py priorizar.py trivy.json kev.json          (Windows; en Linux o macOS, python3)

Escribe en la salida una lista JSON, de lo más urgente a lo menos. Solo la biblioteca estándar de Python.
"""

import json
import sys


def leer(ruta: str) -> dict:
    with open(ruta, encoding="utf-8-sig") as f:
        return json.load(f)


def priorizar(trivy: dict, kev: dict) -> list[dict]:
    # Completa: saca los avisos, quita los repetidos, mira cuáles están en KEV y ordénalos.
    return []


if __name__ == "__main__":
    print(json.dumps(priorizar(leer(sys.argv[1]), leer(sys.argv[2])), indent=2))
