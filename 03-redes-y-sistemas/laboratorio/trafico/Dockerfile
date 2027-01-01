FROM alpine:3.22
RUN apk add --no-cache bash python3 tshark
COPY *.py /laboratorio/
WORKDIR /practica
CMD ["sh", "-c", "python3 /laboratorio/captura.py /laboratorio/trafico.dat /practica/captura.pcap && echo 'Captura lista.' && exec sleep infinity"]
