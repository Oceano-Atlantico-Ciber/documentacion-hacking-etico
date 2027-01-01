"""Hace el inventario de una red: equipos, servicios, cuentas y fallos conocidos.

    python3 inventariar.py

Lee alcance.json, avisos.json y nombres.txt, y escribe inventario.json.
"""

import json
import smtplib
import subprocess
import xml.etree.ElementTree as ET


def leer_json(fichero):
    with open(fichero, encoding="utf-8") as f:
        return json.load(f)


def escanear(alcance):
    """Lanza nmap sobre las direcciones permitidas, sin las excluidas, y devuelve su informe en XML."""
    # Completa: qué opciones de nmap necesitas y qué direcciones le das.
    orden = ["nmap", "-oX", "-"]
    return subprocess.run(orden, capture_output=True, text=True, check=True).stdout


def leer_equipos(informe):
    """Convierte el XML de nmap en la lista de equipos, cada uno con sus servicios abiertos."""
    equipos = []
    for host in ET.fromstring(informe).iter("host"):
        direccion = host.find("address[@addrtype='ipv4']").get("addr")
        servicios = []
        # Completa: recorre los puertos de este equipo y apunta los abiertos, con su programa y su versión.
        equipos.append({"direccion_ip": direccion, "servicios": servicios})
    return equipos


def buscar_vulnerabilidades(programa, version, avisos):
    """Los identificadores CVE de los avisos que afectan a esa versión de ese programa."""
    # Completa.
    return []


def buscar_cuentas(direccion, puerto, nombres):
    """Pregunta al servidor de correo por cada nombre y devuelve los que existen."""
    # Completa.
    return []


def main():
    alcance = leer_json("alcance.json")
    avisos = leer_json("avisos.json")
    with open("nombres.txt", encoding="utf-8") as f:
        nombres = f.read().split()

    equipos = leer_equipos(escanear(alcance))
    cuentas = []
    for equipo in equipos:
        for servicio in equipo["servicios"]:
            servicio["vulnerabilidades"] = buscar_vulnerabilidades(servicio["programa"], servicio["version"], avisos)
            if servicio["programa"] == "Exim smtpd":
                cuentas += buscar_cuentas(equipo["direccion_ip"], servicio["puerto"], nombres)

    with open("inventario.json", "w", encoding="utf-8") as f:
        json.dump({"equipos": equipos, "cuentas": cuentas}, f, indent=2)
    print(f"{len(equipos)} equipos y {len(cuentas)} cuentas en inventario.json")


main()
