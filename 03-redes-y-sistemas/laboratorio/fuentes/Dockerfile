FROM alpine:3.22
RUN apk add --no-cache bash bind-tools curl dnsmasq python3
COPY *.py /laboratorio/
WORKDIR /practica
CMD ["python3", "/laboratorio/fuentes.py"]
