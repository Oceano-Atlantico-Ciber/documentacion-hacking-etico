"""Un servidor con permisos mal puestos. Prepara los ficheros y después hace de programador de tareas."""

from __future__ import annotations

import base64
import json
import os
import subprocess
import time
from pathlib import Path

SUDO = {  # lo que la web lanza como administrador: guion, qué dice y la orden
    "tar": ("copiar.sh", "Guarda una copia de las historias en /copias.", "/usr/bin/tar czf /copias/historias.tgz -C /srv historias"),
    "find": ("limpiar.sh", "Borra de /copias lo que tiene más de 30 días.", "/usr/bin/find /copias -mtime +30 -delete"),
}


def escribir(ruta: str, texto: str, permisos: int) -> None:
    f = Path(ruta)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(texto, encoding="utf-8")
    f.chmod(permisos)


def montar(d: dict) -> str:
    """Deja el servidor preparado y devuelve la tarea periódica."""
    with open("/etc/hosts", "a", encoding="utf-8") as f:  # sin esto, sudo avisa de que no conoce su propio nombre
        f.write(f"127.0.1.1 {os.uname().nodename}\n")
    subprocess.run(["useradd", "-m", "-s", "/bin/bash", "web"], check=True)
    escribir("/root/prueba.txt", d["prueba"] + "\n", 0o600)
    os.chmod("/root", 0o700)
    escribir("/srv/historias/enero.csv", "paciente;motivo\nAdela Ruiz;revision\n", 0o600)
    os.chmod("/srv/historias", 0o700)
    escribir("/copias/LEEME", "Copias de seguridad del hospital\n", 0o600)
    os.chmod("/copias", 0o755)

    guion, para, orden = SUDO[d["sudo"]]
    escribir(f"/usr/local/bin/{guion}", f"#!/bin/bash\n# {para} Lo lanza la web, con el usuario web.\nsudo -n {orden}\n", 0o755)
    escribir("/etc/sudoers.d/web", f"web ALL=(root) NOPASSWD: {orden.split()[0] if 'sudo' in d['fallos'] else orden}\n", 0o440)

    if "suid" in d["fallos"]:
        os.chmod(f"/usr/bin/{d['suid']}", 0o4755)

    tarea = f"/opt/{d['carpeta']}/informe.sh"
    escribir(tarea, "#!/bin/bash\n# Root lanza este guion cada pocos segundos.\n"
             'echo "Espacio usado: $(df -h / | tail -1 | tr -s " " | cut -d" " -f5)" > /srv/informes/espacio.txt\n', 0o755)
    Path("/srv/informes").mkdir(exist_ok=True)
    if "tarea" in d["fallos"]:
        os.chmod(tarea if d["abierto"] == "fichero" else os.path.dirname(tarea), 0o777)
    return tarea


if __name__ == "__main__":
    tarea = montar(json.loads(base64.b64decode(Path("/laboratorio/permisos.dat").read_text())))
    for f in Path("/laboratorio").iterdir():
        f.unlink()
    print("Servidor en marcha.")
    while True:
        subprocess.run(["/bin/bash", tarea], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        time.sleep(3)
