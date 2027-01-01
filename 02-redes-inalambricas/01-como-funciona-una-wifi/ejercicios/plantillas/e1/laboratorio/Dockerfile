FROM alpine:3.22
RUN apk add --no-cache aircrack-ng bash hostapd iproute2 iw kmod python3 tcpdump util-linux-misc wpa_supplicant
COPY radio.py hospital.py captura.py /laboratorio/
WORKDIR /practica
