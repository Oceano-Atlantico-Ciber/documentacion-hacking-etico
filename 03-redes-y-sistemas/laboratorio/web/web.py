"""La web de recetas del hospital: nginx delante y una aplicación mínima detrás, en el puerto 8000.

Al arrancar crea el certificado de la web, firmado por una autoridad propia del hospital, en /certificados.
"""

from __future__ import annotations

import html
import json
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

NOMBRE, SITIO = "web.hospital-valdesol.example", Path("/certificados")
RECETAS = Path("/run/recetas.jsonl")


def crear_certificado() -> None:
    if (SITIO / "web.crt").exists():
        return
    SITIO.mkdir(exist_ok=True)
    def openssl(*a: str, **k: object) -> None:
        subprocess.run(["openssl", *a], check=True, capture_output=True, **k)
    openssl("req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-nodes", "-days", "365", "-subj", "/CN=Autoridad del Hospital Valdesol",
            "-addext", "basicConstraints=critical,CA:TRUE", "-addext", "keyUsage=critical,keyCertSign", "-keyout", "/tmp/ca.key", "-out", str(SITIO / "ca.crt"))
    openssl("req", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-nodes", "-subj", f"/CN={NOMBRE}", "-keyout", str(SITIO / "web.key"), "-out", "/tmp/web.csr")
    Path("/tmp/ext").write_text(f"subjectAltName=DNS:{NOMBRE}\nauthorityKeyIdentifier=keyid\nsubjectKeyIdentifier=hash\n")
    openssl("x509", "-req", "-in", "/tmp/web.csr", "-CA", str(SITIO / "ca.crt"), "-CAkey", "/tmp/ca.key", "-CAcreateserial", "-days", "365", "-extfile", "/tmp/ext",
            "-out", str(SITIO / "web.crt"))


class Aplicacion(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def pagina(self, titulo: str, texto: str, estado: int = 200) -> None:
        datos = f"<html><body>\n<h1>{titulo}</h1>\n<p>{html.escape(texto)}</p>\n</body></html>\n".encode()
        self.send_response(estado)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self) -> None:
        paginas = {"/": ("Hospital Valdesol", "Recetas y turnos"), "/turnos": ("Turnos", "Esta noche: planta 3")}
        self.pagina(*paginas[self.path]) if self.path in paginas else self.pagina("No existe", self.path, 404)

    def do_POST(self) -> None:
        cuerpo = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode("utf-8", "replace")
        if self.path != "/recetas":
            return self.pagina("No existe", self.path, 404)
        receta = {k: v[0] for k, v in parse_qs(cuerpo).items()}
        with RECETAS.open("a", encoding="utf-8") as f:
            f.write(json.dumps(receta) + "\n")
        texto = ", ".join(f"{k}: {v}" for k, v in receta.items())
        print(f"Receta guardada. {texto}", flush=True)
        self.pagina("Receta guardada", f"{receta.get('medicamento', '')} para {receta.get('paciente', '')}")

    def log_message(self, *_: object) -> None:
        pass


if __name__ == "__main__":
    crear_certificado()
    threading.Thread(target=ThreadingHTTPServer(("127.0.0.1", 8000), Aplicacion).serve_forever, daemon=True).start()
    prueba = subprocess.run(["nginx", "-t"], capture_output=True, text=True)
    if prueba.returncode:
        print("nginx.conf tiene un error:\n" + "\n".join(l for l in prueba.stderr.splitlines() if "emerg" in l), flush=True)
        raise SystemExit(1)
    servidor = subprocess.Popen(["nginx", "-g", "daemon off;"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("Web en marcha.", flush=True)
    raise SystemExit(servidor.wait())
