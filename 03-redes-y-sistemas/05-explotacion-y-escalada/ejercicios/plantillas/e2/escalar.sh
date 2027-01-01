#!/bin/bash
# Llega a administrador desde la cuenta «web» y escribe el contenido de /root/prueba.txt.
#
#   bash escalar.sh sudo
#   bash escalar.sh suid
#   bash escalar.sh tarea

con_sudo() {
    echo "Completa con_sudo"
}

con_suid() {
    echo "Completa con_suid"
}

con_tarea() {
    # Deja el guion como estaba cuando termines.
    echo "Completa con_tarea"
}

case "$1" in
    sudo) con_sudo ;;
    suid) con_suid ;;
    tarea) con_tarea ;;
    *) echo "Uso: bash escalar.sh sudo|suid|tarea" ;;
esac
