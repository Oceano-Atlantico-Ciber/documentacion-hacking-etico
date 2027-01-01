"""Un servidor Linux del laboratorio en marcha, para probar el guion del alumno (unidad 1)."""

from __future__ import annotations

from .contenedores import Salida, docker
from .montaje import Montaje, azar


def revisar(guion: str, datos: dict) -> tuple[Salida, str]:
    """Lo que escribe el guion, ejecutado con la cuenta auditor, y la dirección IP del servidor."""
    with Montaje() as m:
        red, prefijo = m.red()
        ip = f"{prefijo}.{azar.randrange(10, 250)}"
        # CHOWN es para que el servidor reparta sus ficheros entre varios dueños; el guion se ejecuta sin ningún permiso.
        contenedor = m.equipo("servidor", red, ip, "--hostname", datos["nombre"], permisos=("CHOWN",), datos=datos, listo="en marcha")
        docker("exec", "-i", "-u", "auditor", contenedor, "sh", "-c", "cat > /tmp/revisar_servidor.sh", entrada=guion)
        return m.ejecutar(contenedor, "bash", "revisar_servidor.sh", segundos=20, carpeta="/tmp", usuario="auditor"), ip
