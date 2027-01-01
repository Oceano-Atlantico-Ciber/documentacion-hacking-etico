"""Todos los equipos del hospital en un solo contenedor, cada uno con su dirección IP y sus servicios.

Los servicios son imitaciones: saludan como el programa de verdad, con su versión, y poco más. Quien toca una
dirección que no está permitida queda apuntado.
"""

from __future__ import annotations

import base64
import json
import socket
import struct
import subprocess
import threading
import time
from pathlib import Path

DATOS = json.loads(base64.b64decode(Path(__file__).with_name("red.dat").read_text()))
TOCADOS = Path("/run/tocados")


def atender(c: socket.socket, s: dict) -> None:
    programa, version = s["programa"], s["version"]
    c.settimeout(20)
    try:
        if programa == "OpenSSH":
            c.sendall(f"SSH-2.0-OpenSSH_{version}\r\n".encode())
            c.recv(1024)
        elif programa in ("Apache httpd", "nginx"):
            pedido = c.recv(4096)
            servidor = f"Apache/{version} (Unix)" if programa == "Apache httpd" else f"nginx/{version}"
            cuerpo = f"<html><head><title>{s['titulo']}</title></head><body><h1>{s['titulo']}</h1></body></html>\n".encode()
            estado = "200 OK" if pedido.startswith((b"GET / ", b"HEAD / ")) else "404 Not Found" if pedido.startswith((b"GET ", b"HEAD ")) else "400 Bad Request"
            c.sendall(f"HTTP/1.1 {estado}\r\nServer: {servidor}\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: {len(cuerpo)}\r\nConnection: close\r\n\r\n".encode() + cuerpo)
        elif programa in ("vsftpd", "ProFTPD"):
            c.sendall((f"220 (vsFTPd {version})\r\n" if programa == "vsftpd" else f"220 ProFTPD {version} Server (Hospital) [{c.getsockname()[0]}]\r\n").encode())
            while orden := c.recv(1024):
                if orden.upper().startswith(b"QUIT"):
                    c.sendall(b"221 Goodbye.\r\n")
                    break
                c.sendall(b"530 Please login with USER and PASS.\r\n")
        else:
            correo(c, version)
    except OSError:
        pass
    finally:
        c.close()


def correo(c: socket.socket, version: str) -> None:
    c.sendall(f"220 correo.hospital-valdesol.example ESMTP Exim {version} {time.strftime('%a, %d %b %Y %H:%M:%S +0000', time.gmtime())}\r\n".encode())
    for linea in c.makefile("rb"):
        orden, _, resto = linea.decode("ascii", "replace").strip().partition(" ")
        orden, nombre = orden.upper(), resto.strip("<> ").partition("@")[0].lower()
        if orden == "VRFY":
            r = f"250 2.1.5 <{nombre}@hospital-valdesol.example>" if nombre in DATOS["cuentas"] else f"550 5.1.1 <{nombre}>: unknown user"
        elif orden in ("HELO", "EHLO"):
            r = "250 correo.hospital-valdesol.example Hello"
        elif orden == "QUIT":
            c.sendall(b"221 Bye\r\n")
            return
        else:
            r = "250 OK" if orden in ("NOOP", "RSET") else "500 unrecognized command"
        c.sendall(f"{r}\r\n".encode())


def servir(ip: str, s: dict) -> None:
    puerta = socket.create_server((ip, s["puerto"]), backlog=128)
    while True:
        c, _ = puerta.accept()
        threading.Thread(target=atender, args=(c, s), daemon=True).start()


def vigilar() -> None:
    """Apunta qué direcciones no permitidas reciben algo, aunque solo sea la pregunta de si están encendidas."""
    vigiladas, avisadas = {socket.inet_aton(ip): ip for ip in DATOS["no_permitidas"]}, set()
    oido = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.htons(3))
    oido.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4 << 20)
    while True:
        trama, origen = oido.recvfrom(128)
        if origen[2] == socket.PACKET_OUTGOING:
            continue
        tipo = struct.unpack("!H", trama[12:14])[0]
        destino = trama[38:42] if tipo == 0x0806 else trama[30:34] if tipo == 0x0800 else b""
        ip = vigiladas.get(destino)
        if ip and ip not in avisadas:
            avisadas.add(ip)
            TOCADOS.write_text("\n".join(sorted(avisadas)) + "\n")
            print(f"AVISO: alguien ha tocado {ip}, que no está permitida.", flush=True)


if __name__ == "__main__":
    for e in DATOS["equipos"]:
        subprocess.run(["ip", "address", "add", f"{e['direccion_ip']}/24", "dev", "eth0"], check=True)
        for s in e["servicios"]:
            threading.Thread(target=servir, args=(e["direccion_ip"], s), daemon=True).start()
    threading.Thread(target=vigilar, daemon=True).start()
    time.sleep(1)
    print("Red en marcha.", flush=True)
    threading.Event().wait()
