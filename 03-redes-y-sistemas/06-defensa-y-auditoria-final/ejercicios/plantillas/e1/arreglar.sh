#!/bin/bash
# Cierra los fallos de un equipo sin estropear lo que tiene que seguir funcionando.
# Se ejecuta una vez en cada equipo, como administrador: bash arreglar.sh web|archivos|datos

# Direcciones que puedes necesitar. Docker las da a partir del nombre de cada equipo.
WEB=$(getent hosts web | cut -d' ' -f1)
ADMINISTRACION=$(getent hosts administracion | cut -d' ' -f1)

case "$1" in
  web)
    # Cambia la configuración de nginx y haz que la vuelva a leer.
    ;;
  archivos)
    # Cambia la configuración de vsftpd y haz que la vuelva a leer.
    ;;
  datos)
    # Filtra las conexiones con nftables.
    ;;
esac
