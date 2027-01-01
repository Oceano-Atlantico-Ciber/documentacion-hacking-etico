#!/bin/sh
# Apache ejecuta este programa cuando alguien pide una cita.
read -r datos
echo "Content-Type: text/plain; charset=utf-8"
echo
echo "Cita pedida: $datos"
