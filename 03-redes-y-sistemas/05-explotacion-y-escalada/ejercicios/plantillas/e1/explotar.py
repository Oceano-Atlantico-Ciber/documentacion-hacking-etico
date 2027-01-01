"""Comprueba si un Apache tiene el fallo CVE-2021-41773 y lo demuestra.

    python3 explotar.py leer http://web/@DOCUMENTOS@/ /srv/prueba.txt
    python3 explotar.py ejecutar http://web/@PROGRAMAS@/ "id"

La dirección es la de una carpeta de la web: una de documentos para leer, una de programas para ejecutar.
"""

import http.client
import sys
from urllib.parse import urlsplit


def pedir(direccion, metodo, camino, cuerpo=None):
    """Hace una petición con el camino tal cual, sin corregirlo como haría un navegador.

    Devuelve el número de respuesta (200 es que ha ido bien) y el texto. Ya está hecha.
    """
    servidor = http.client.HTTPConnection(urlsplit(direccion).netloc, timeout=10)
    servidor.request(metodo, camino, cuerpo.encode() if cuerpo else None)
    respuesta = servidor.getresponse()
    return respuesta.status, respuesta.read().decode("utf-8", "replace")


def leer(direccion, fichero):
    """El contenido de ese fichero del servidor, o None si el servidor no es vulnerable."""
    carpeta = urlsplit(direccion).path  # por ejemplo, /@DOCUMENTOS@/
    # Completa.
    return None


def ejecutar(direccion, orden):
    """Lo que escribe esa orden en el servidor, o None si el servidor no es vulnerable."""
    carpeta = urlsplit(direccion).path
    # Completa.
    return None


def main():
    accion, direccion, dato = sys.argv[1:]
    resultado = leer(direccion, dato) if accion == "leer" else ejecutar(direccion, dato)
    if resultado is None:
        print("No vulnerable")
        sys.exit(1)
    print(resultado, end="")


main()
