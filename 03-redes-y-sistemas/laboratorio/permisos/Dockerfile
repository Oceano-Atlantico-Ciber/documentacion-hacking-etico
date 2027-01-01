FROM debian:13-slim
RUN apt-get update && apt-get install -y --no-install-recommends sudo python3-minimal procps nano && rm -rf /var/lib/apt/lists/*
COPY permisos.* /laboratorio/
CMD ["python3", "-u", "/laboratorio/permisos.py"]
