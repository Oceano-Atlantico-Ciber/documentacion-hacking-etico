FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends dsniff iproute2 iptables procps tcpdump && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir mitmproxy==12.1.2
# Para que los errores de modificar.py salgan en el momento.
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /practica
CMD ["sleep", "infinity"]
