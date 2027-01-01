"""Busca usuarios y claves que viajan sin cifrar en una captura de red.

    python3 buscar_credenciales.py captura.pcap

Escribe credenciales.json.
"""

import base64
import json
import subprocess
import sys

# Nombres habituales de los campos de un formulario de entrada.
CAMPOS_USUARIO = ["usuario", "user", "username", "login", "email"]
CAMPOS_CLAVE = ["clave", "password", "passwd", "pass", "pwd"]


def leer_mensajes(captura):
    """Los mensajes web y FTP que los clientes envían, en orden. Ya está hecha. Cada mensaje tiene:

    conversacion   un número: los mensajes de la misma conexión llevan el mismo
    ip_servidor    a quién va dirigido
    autorizacion   la cabecera Authorization, o "" si no lleva
    formulario     los campos del formulario, como {"usuario": "laura", "turno": "noche"}, o {} si no lleva
    ftp_orden      la orden de FTP, como "USER", o "" si no es FTP
    ftp_dato       lo que va detrás de la orden
    """
    campos = ["tcp.stream", "ip.dst", "http.authorization", "urlencoded-form.key", "urlencoded-form.value",
              "ftp.request.command", "ftp.request.arg"]
    orden = ["tshark", "-r", captura, "-Y", "http.request or ftp.request.command", "-T", "fields", "-E", "aggregator=|"]
    for campo in campos:
        orden += ["-e", campo]
    mensajes = []
    for linea in subprocess.run(orden, capture_output=True, text=True, check=True).stdout.splitlines():
        conversacion, ip, autorizacion, claves, valores, ftp_orden, ftp_dato = linea.split("\t")
        formulario = dict(zip(claves.split("|"), valores.split("|"))) if claves else {}
        mensajes.append({"conversacion": int(conversacion), "ip_servidor": ip, "autorizacion": autorizacion,
                         "formulario": formulario, "ftp_orden": ftp_orden, "ftp_dato": ftp_dato})
    return mensajes


def buscar_en_formularios(mensajes):
    """Los formularios que llevan un campo de usuario y otro de clave."""
    encontradas = []
    # Completa. Añade cada hallazgo así:
    # encontradas.append({"protocolo": "http", "ip_servidor": ..., "usuario": ..., "clave": ...})
    return encontradas


def buscar_en_cabeceras(mensajes):
    """Las cabeceras Authorization de tipo Basic. También son "protocolo": "http"."""
    encontradas = []
    # Completa.
    return encontradas


def buscar_en_ftp(mensajes):
    """Las órdenes USER y PASS de una misma conversación. Son "protocolo": "ftp"."""
    encontradas = []
    # Completa.
    return encontradas


def main():
    mensajes = leer_mensajes(sys.argv[1])
    todas = buscar_en_formularios(mensajes) + buscar_en_cabeceras(mensajes) + buscar_en_ftp(mensajes)
    credenciales = []
    for c in todas:
        if c not in credenciales:
            credenciales.append(c)
    with open("credenciales.json", "w", encoding="utf-8") as f:
        json.dump(credenciales, f, indent=2, ensure_ascii=False)
    print(f"{len(credenciales)} credenciales en credenciales.json")


main()
