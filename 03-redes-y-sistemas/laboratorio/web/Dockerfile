FROM nginx:1.27-alpine
RUN apk add --no-cache openssl python3
COPY web.py /laboratorio/
ENTRYPOINT ["python3", "-u", "/laboratorio/web.py"]
