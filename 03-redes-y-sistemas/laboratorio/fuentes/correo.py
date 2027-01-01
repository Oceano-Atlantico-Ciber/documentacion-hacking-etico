"""Lo que hace con un correo el servidor que lo recibe, según los registros SPF y DMARC del dominio que dice enviarlo.

    python3 /laboratorio/correo.py registros_correo.json

Es una versión reducida: entiende las partes de SPF y DMARC que salen en el tema.
"""

from __future__ import annotations

import base64
import ipaddress
import json
import sys
from pathlib import Path


class RegistroMal(Exception):
    """El registro no se puede leer: un servidor de verdad lo descartaría."""


def spf(valor: str, ip: str, dns: dict, dominio: str, nivel: int = 0) -> str:
    """El resultado de SPF para un correo que llega desde esa dirección: pass, fail, softfail o neutral."""
    partes = valor.split()
    if not partes or partes[0].lower() != "v=spf1":
        raise RegistroMal("el registro SPF está vacío o no empieza por v=spf1")
    for parte in partes[1:]:
        signo, regla = (parte[0], parte[1:]) if parte[0] in "+-~?" else ("+", parte)
        nombre, _, dato = regla.partition(":")
        nombre = nombre.lower()
        if nombre == "all" and not dato:
            acierta = True
        elif nombre == "ip4":
            try:
                acierta = ipaddress.ip_address(ip) in ipaddress.ip_network(dato, strict=False)
            except ValueError:
                raise RegistroMal(f"«{parte}» no lleva una dirección IP válida")
        elif nombre == "mx":
            acierta = ip in dns["mx"].get(dato or dominio, [])
        elif nombre == "a":
            acierta = ip in dns["a"].get(dato or dominio, [])
        elif nombre == "include":
            incluido = dns["spf"].get(dato)
            if incluido is None or nivel > 5:
                raise RegistroMal(f"«{parte}»: ese dominio no tiene registro SPF")
            acierta = spf(incluido, ip, dns, dato, nivel + 1) == "pass"
        else:
            raise RegistroMal(f"no se entiende «{parte}»")
        if acierta:
            return {"+": "pass", "-": "fail", "~": "softfail", "?": "neutral"}[signo]
    return "neutral"


def dmarc(valor: str) -> dict[str, str]:
    partes = [x.strip() for x in valor.split(";") if x.strip()]
    campos = {k.strip().lower(): v.strip() for k, _, v in (x.partition("=") for x in partes)}
    if not partes or partes[0].replace(" ", "") != "v=DMARC1":
        raise RegistroMal("el registro DMARC está vacío o no empieza por v=DMARC1")
    politicas = ("none", "quarantine", "reject")
    if campos.get("p") not in politicas or campos.get("sp", "none") not in politicas:
        raise RegistroMal("en DMARC, p y sp solo pueden ser none, quarantine o reject")
    return campos


def destino(registros: dict[str, str], ip: str, remitente: str, dns: dict, dominio: str) -> str:
    """Dónde acaba el correo: entregado, spam o rechazado. remitente es el dominio que se ve en el «De:»."""
    resultado, campos = spf(registros["spf"], ip, dns, dominio), dmarc(registros["dmarc"])
    # Un subdominio inventado no tiene registro SPF, así que nunca supera la comprobación.
    if remitente == dominio and resultado == "pass":
        return "entregado"
    politica = campos["p"] if remitente == dominio else campos.get("sp", campos["p"])
    if campos.get("pct", "100") != "100":
        politica = "none"  # solo se aplica a una parte: alguno se cuela
    return {"none": "entregado", "quarantine": "spam", "reject": "rechazado"}[politica]


def probar(registros: dict[str, str], caso: dict) -> list[dict]:
    """Cada correo de prueba, con lo que tendría que pasar y lo que pasa."""
    return [{**c, "pasa": destino(registros, c["ip"], c["remitente"], caso["dns"], caso["dominio"])} for c in caso["correos"]]


def main() -> int:
    if len(sys.argv) != 2:
        print("Uso: python3 /laboratorio/correo.py registros_correo.json")
        return 2
    caso = json.loads(base64.b64decode(Path(__file__).with_name("fuentes.dat").read_text()))["correo"]
    try:
        registros = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
        for clave, nombre in (("spf", caso["dominio"]), ("dmarc", f"_dmarc.{caso['dominio']}")):
            if registros[clave]["nombre"].strip().lower().rstrip(".") != nombre:
                raise RegistroMal(f"el nombre de «{clave}» no es donde lo buscan los servidores de correo")
        resultados = probar({k: registros[k]["valor"] for k in ("spf", "dmarc")}, caso)
    except (RegistroMal, OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        print(f"No se pueden leer los registros: {e}")
        return 1
    for r in resultados:
        print(f"{'✓' if r['pasa'] == r['debe'] else '✗'} {r['que']}: {r['pasa']} (tiene que salir {r['debe']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
