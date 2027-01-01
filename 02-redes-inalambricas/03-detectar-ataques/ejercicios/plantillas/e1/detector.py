"""Busca ataques en lo que ha oído un sensor Wi-Fi.

Uso: python detector.py <tramas.jsonl> <autorizados.json>
"""

import json
import sys

LIMITE = 10    # tramas de desautenticación
VENTANA = 10   # segundos


def desconexiones_masivas(tramas):
    """Una alerta por cada BSSID que manda LIMITE desautenticaciones, o más, en VENTANA segundos o menos."""
    alertas = []
    # Escribe aquí tu código. Cada alerta es un diccionario como este:
    # {"tipo": "desconexion_masiva", "bssid": "02:...", "segundo": 12.5}
    return alertas


def puntos_acceso_falsos(tramas, autorizados):
    """Una alerta por cada punto de acceso que usa un nombre del hospital sin estar en la lista."""
    alertas = []
    # Escribe aquí tu código. Cada alerta es un diccionario como este:
    # {"tipo": "punto_acceso_falso", "nombre": "HVALDESOL-...", "bssid": "02:...", "canal": 6}
    return alertas


def main():
    with open(sys.argv[1], encoding="utf-8") as f:
        tramas = [json.loads(linea) for linea in f if linea.strip()]
    with open(sys.argv[2], encoding="utf-8") as f:
        autorizados = json.load(f)
    alertas = desconexiones_masivas(tramas) + puntos_acceso_falsos(tramas, autorizados)
    print(json.dumps({"alertas": alertas}, indent=2))


if __name__ == "__main__":
    main()
