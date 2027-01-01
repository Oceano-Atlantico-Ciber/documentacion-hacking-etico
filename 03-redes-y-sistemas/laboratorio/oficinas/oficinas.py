"""Los tres equipos de la auditoría final: web (nginx), archivos (vsftpd) y datos (Redis).

Es la misma imagen para los tres; la variable EQUIPO dice cuál es. Cada uno tiene un descuido de configuración.
"""

from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

PAGINA = '<!doctype html><html lang="es"><meta charset="utf-8"><title>{0}</title><h1>{0}</h1>\n{1}\n</html>\n'


def escribir(ruta: str, texto: str) -> None:
    f = Path(ruta)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(texto, encoding="utf-8")


def tamano(linea: str) -> str:
    """Lo que ocupa de verdad esa respuesta, para que el registro cuadre con las visitas de ahora."""
    _, _, _, _, _, _, ruta, _, estado, *_ = linea.split()
    f = Path("/srv/web" + ruta + ("index.html" if ruta.endswith("/") else ""))
    return {"404": "146", "301": "162"}.get(estado) or str(f.stat().st_size if f.is_file() else 311)  # si no hay página, es la lista de la carpeta


def web(d: dict) -> list[str]:
    bloque = (f"    location /{d['carpeta']}/ {{\n        autoindex on;\n    }}\n" if d["fallo_web"] == "listado-abierto" else
              f"    location /{d['carpeta']}/ {{\n        # Página del puesto de administración.\n    }}\n")
    escribir("/etc/nginx/http.d/default.conf", "server {\n    listen 80;\n    root /srv/web;\n    access_log /var/log/nginx/access.log;\n\n"
             "    location / {\n        try_files $uri $uri/ =404;\n    }\n\n" + bloque + "}\n")
    escribir("/srv/web/index.html", PAGINA.format("Hospital Valdesol", "<p>Citas y horarios.</p>"))
    escribir("/srv/web/horarios.html", PAGINA.format("Horarios", "<p>Consultas de 8:00 a 20:00.</p>"))
    if d["fallo_web"] == "listado-abierto":
        escribir(f"/srv/web/{d['carpeta']}/{d['fichero_web']}", d["contenidos"]["web"])
    else:
        escribir(f"/srv/web/{d['carpeta']}/index.html", PAGINA.format("Administración", f"<pre>\n{d['contenidos']['web']}</pre>"))
    escribir("/var/log/nginx/access.log", "".join(x.replace("@BYTES@", tamano(x)) + "\n" for x in d["registro"]))
    return ["nginx", "-g", "daemon off;"]


def archivos(d: dict) -> list[str]:
    subprocess.run(["adduser", "-D", "-s", "/bin/bash", "turnos"], check=True)
    subprocess.run(["chpasswd"], input=f"turnos:{d['clave_ftp']}\n", text=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    escribir("/home/turnos/turnos.csv", "dia;persona\nlunes;nuria\nmartes;hugo\n")
    escribir(f"/srv/ftp/{d['fichero_ftp']}", d["contenidos"]["archivos"])
    os.chmod("/srv/ftp", 0o755)
    escribir("/etc/vsftpd/vsftpd.conf", "# Quién puede entrar\nanonymous_enable=YES\nanon_root=/srv/ftp\nlocal_enable=YES\n\n# Cómo trabaja\nlisten=YES\n"
             "write_enable=NO\nseccomp_sandbox=NO\nconnect_from_port_20=NO\npasv_min_port=30000\npasv_max_port=30010\n"
             "xferlog_enable=YES\nvsftpd_log_file=/var/log/vsftpd.log\n")
    return ["vsftpd", "/etc/vsftpd/vsftpd.conf"]


def datos(d: dict) -> list[str]:
    escribir("/tmp/carga.txt", "".join(f"SET {clave} {json.dumps(texto, ensure_ascii=False)}\n" for clave, texto in
                                         (("citas:hoy", "42"), (d["clave_redis"], d["contenidos"]["datos"]))))
    return ["redis-server", "--bind", "0.0.0.0", "--protected-mode", "no", "--save", "", "--loglevel", "warning"]


if __name__ == "__main__":
    d, equipo = json.loads(base64.b64decode(Path("/laboratorio/oficinas.dat").read_text())), os.environ["EQUIPO"]
    shutil.rmtree("/laboratorio")
    orden = {"web": web, "archivos": archivos, "datos": datos}[equipo](d)
    proceso = subprocess.Popen(orden, stdout=subprocess.DEVNULL)
    if equipo == "datos":
        while subprocess.run(["redis-cli", "ping"], capture_output=True).stdout != b"PONG\n":
            time.sleep(0.2)
        subprocess.run(["redis-cli"], stdin=open("/tmp/carga.txt", encoding="utf-8"), check=True, stdout=subprocess.DEVNULL)
        os.remove("/tmp/carga.txt")
    print("Equipo en marcha.")
    while True:  # si el servicio se para, vuelve a arrancar con la configuración que haya
        proceso.wait()
        time.sleep(1)
        proceso = subprocess.Popen(orden, stdout=subprocess.DEVNULL)
