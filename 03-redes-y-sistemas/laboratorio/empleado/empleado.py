"""Una persona del hospital que envía una receta cada pocos segundos, con un navegador que se comporta como los de verdad:

- sigue las redirecciones,
- comprueba que el certificado lo ha firmado la autoridad del hospital y no envía nada si no es así,
- si la web dice Strict-Transport-Security, no vuelve a entrar sin cifrar.
"""

from __future__ import annotations

import json
import random
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

NOMBRE = "web.hospital-valdesol.example"
AUTORIDAD, RONDAS = Path("/certificados/ca.crt"), Path("/run/rondas.jsonl")
PACIENTES = ("Adela Ruiz", "Blas Ortega", "Clara Nieto", "Dario Campos", "Eva Molina", "Felix Soler", "Gema Prieto", "Ivan Rojas")
MEDICAMENTOS = ("paracetamol", "ibuprofeno", "omeprazol", "amoxicilina", "heparina")


class Navegador:
    def __init__(self) -> None:
        self.solo_https = False

    def abrir(self, direccion: str, formulario: dict | None = None) -> tuple[str, str]:
        """La dirección en la que acaba y la página."""
        contexto = ssl.create_default_context(cafile=str(AUTORIDAD) if AUTORIDAD.exists() else None)
        datos = urllib.parse.urlencode(formulario).encode() if formulario else None
        abridor = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=contexto))
        with abridor.open(direccion, data=datos, timeout=6) as r:
            if r.url.startswith("https://") and "max-age=" in r.headers.get("Strict-Transport-Security", "") and "max-age=0" not in r.headers["Strict-Transport-Security"]:
                self.solo_https = True
            return r.url, r.read().decode("utf-8", "replace")


def ronda(navegador: Navegador) -> dict:
    receta = {"paciente": random.choice(PACIENTES), "medicamento": random.choice(MEDICAMENTOS), "dosis": str(random.randint(1, 9))}
    hecho: dict = {"receta": receta, "enviada": False}
    try:
        final, _ = navegador.abrir(f"{'https' if navegador.solo_https else 'http'}://{NOMBRE}/")
        base = final.split("://")[0] + f"://{NOMBRE}"
        hecho["cifrado"], hecho["solo_https"] = base.startswith("https"), navegador.solo_https
        _, hecho["turnos"] = navegador.abrir(base + "/turnos")
        _, hecho["respuesta"] = navegador.abrir(base + "/recetas", receta)
        hecho["enviada"] = True
        print(f"Envío por {base.split(':')[0]}: {receta['medicamento']} para {receta['paciente']}, {receta['dosis']} mg")
        print("  La web contesta: " + " ".join(hecho["respuesta"].replace("<", " <").split("<body>")[-1].split("</body>")[0].split()))
    except (OSError, ValueError) as e:
        hecho["error"] = str(e)
        print("No envío la receta: el certificado no es del hospital." if "CERTIFICATE_VERIFY_FAILED" in str(e) else f"No puedo entrar en la web: {e}")
    return hecho


if __name__ == "__main__":
    navegador = Navegador()
    print("Empleado en marcha.")
    while True:
        hecho = ronda(navegador)
        with RONDAS.open("a", encoding="utf-8") as f:
            f.write(json.dumps(hecho) + "\n")
        time.sleep(3)
