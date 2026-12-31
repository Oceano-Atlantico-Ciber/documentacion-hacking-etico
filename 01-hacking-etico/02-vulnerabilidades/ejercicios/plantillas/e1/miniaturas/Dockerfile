FROM python:3.11-alpine
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py ./
# Gunicorn guarda un fichero en la carpeta personal, y nobody no tiene ninguna.
ENV HOME=/tmp
USER nobody
EXPOSE 8000
ENTRYPOINT ["gunicorn", "--bind", "0.0.0.0:8000", "--worker-tmp-dir", "/dev/shm", "main:app"]
