FROM debian:13-slim
RUN apt-get update && apt-get install -y --no-install-recommends iproute2 procps python3-minimal \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --create-home --shell /bin/bash --comment "Auditoria externa" auditor \
 && mkdir --mode 700 /laboratorio
COPY servidor.py /laboratorio/
WORKDIR /practica
CMD ["python3", "/laboratorio/servidor.py"]
