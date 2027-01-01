#!/bin/bash
# Revisa un servidor Linux sin cambiar nada. Escribe un dato por línea, con su palabra delante:
#
#   direccion_ip 10.20.30.40
#   puerto_en_red 443
#   usuario_con_terminal laura
#   fichero_modificable /srv/turnos/enero.csv
#
#   bash revisar_servidor.sh

# 1. Dirección IP de la tarjeta eth0. Ya está hecho.
ip -4 -o address show eth0 | awk '{print $4}' | cut -d/ -f1 | sed 's/^/direccion_ip /'

# 2. Puertos TCP que se pueden usar desde la red.


# 3. Usuarios que pueden abrir una terminal.


# 4. Ficheros de /etc, /opt y /srv que puede cambiar cualquier usuario.

