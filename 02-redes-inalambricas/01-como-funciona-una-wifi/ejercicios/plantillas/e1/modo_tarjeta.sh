#!/bin/bash
# Cambia el modo de una tarjeta Wi-Fi.
#
#   bash modo_tarjeta.sh <tarjeta> <modo> [canal]          (el canal, solo en modo monitor)
#
#   bash modo_tarjeta.sh wlan0 infraestructura
#   bash modo_tarjeta.sh wlan0 adhoc
#   bash modo_tarjeta.sh wlan0 monitor 6

tarjeta=$1
modo=$2
canal=$3

case $modo in
  infraestructura)
    ip link set "$tarjeta" down
    iw dev "$tarjeta" set type managed
    ip link set "$tarjeta" up
    ;;
  adhoc)
    echo "Falta completar el modo adhoc"
    exit 1
    ;;
  monitor)
    echo "Falta completar el modo monitor"
    exit 1
    ;;
  *)
    echo "Modo desconocido: $modo"
    exit 1
    ;;
esac
