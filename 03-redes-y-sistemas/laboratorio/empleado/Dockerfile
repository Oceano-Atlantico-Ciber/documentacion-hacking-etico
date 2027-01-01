FROM alpine:3.22
RUN apk add --no-cache python3
RUN mkdir /certificados
COPY empleado.py /laboratorio/
CMD ["python3", "-u", "/laboratorio/empleado.py"]
