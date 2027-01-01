FROM alpine:3.22
RUN apk add --no-cache bash curl iproute2 nftables nginx procps python3 redis vsftpd
COPY oficinas.* /laboratorio/
CMD ["python3", "-u", "/laboratorio/oficinas.py"]
