"""Una Internet de mentira para el auditor: un DNS, un buscador de certificados y un buscador de páginas.

Todo funciona dentro del contenedor, que no tiene red. Las direcciones del hospital no responden: solo se puede
preguntar a las fuentes públicas.
"""

from __future__ import annotations

import base64
import json
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

DATOS = json.loads(base64.b64decode(Path(__file__).with_name("fuentes.dat").read_text()))
DOMINIO = DATOS["dominio"]


def arrancar_dns() -> None:
    lineas = ["no-resolv", "no-hosts", "local=/example/", "address=/certificados.example/127.0.0.1", "address=/buscador.example/127.0.0.1"]
    lineas += [f"host-record={s['nombre']},{s['direccion_ip']}" for s in DATOS["subdominios"]]
    lineas += [f"host-record={DOMINIO},{DATOS['subdominios'][0]['direccion_ip']}", f"mx-host={DOMINIO},{DATOS['servidor_correo']},10"]
    lineas += [f'txt-record={nombre},"{valor}"' for nombre, valor in DATOS["textos"].items()]
    Path("/etc/dnsmasq.conf").write_text("\n".join(lineas) + "\n")
    Path("/etc/resolv.conf").write_text("nameserver 127.0.0.1\n")
    subprocess.run(["dnsmasq"], check=True)


def certificados(pedido: str) -> str:
    filas = [c for c in DATOS["certificados"] if pedido and pedido in c["nombre"]]
    if not filas:
        return "Sin certificados. Uso: http://certificados.example/?dominio=<dominio>\n"
    return "EMITIDO      NOMBRE\n" + "".join(f"{c['emitido']}   {c['nombre']}\n" for c in filas)


def buscador(ruta: str, pedido: str) -> str:
    if ruta.startswith("/copia/"):
        numero = ruta.removeprefix("/copia/")
        if numero.isdigit() and 1 <= int(numero) <= len(DATOS["paginas"]):
            x = DATOS["paginas"][int(numero) - 1]
            return f"{x['titulo']}\n{x['direccion']}\n\n{x['texto']}\n"
        return "No hay ninguna copia con ese número.\n"
    if not pedido or not any(pedido in x["texto"] + x["direccion"] for x in DATOS["paginas"]):
        return "Sin resultados. Uso: http://buscador.example/?q=<dominio>\n"
    return "".join(f"{n}. {x['titulo']}\n   {x['direccion']}\n   Copia guardada: http://buscador.example/copia/{n}\n"
                   for n, x in enumerate(DATOS["paginas"], start=1))


class Web(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        url = urlsplit(self.path)
        valores = {k: v[0].strip().lower() for k, v in parse_qs(url.query).items()}
        sitio = self.headers.get("Host", "").split(":")[0]
        texto = certificados(valores.get("dominio", "")) if sitio == "certificados.example" else buscador(url.path, valores.get("q", ""))
        datos = texto.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def log_message(self, *_: object) -> None:
        pass


if __name__ == "__main__":
    arrancar_dns()
    servidor = ThreadingHTTPServer(("127.0.0.1", 80), Web)
    print("Fuentes públicas en marcha.", flush=True)
    servidor.serve_forever()
