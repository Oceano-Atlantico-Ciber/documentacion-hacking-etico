"""Miniaturas de las fotos que suben los pacientes de la clínica.

GET  /salud
POST /miniatura     una imagen en el cuerpo -> la misma en PNG, de 128 píxeles de lado como mucho
"""

import io

from flask import Flask, jsonify, request, send_file
from PIL import Image, UnidentifiedImageError

app = Flask(__name__)


@app.get("/salud")
def salud():
    return jsonify(estado="ok")


@app.post("/miniatura")
def miniatura():
    try:
        foto = Image.open(io.BytesIO(request.get_data()))
        foto.thumbnail((128, 128), Image.ANTIALIAS)
    except UnidentifiedImageError:
        return jsonify(error="eso no es una imagen"), 400
    salida = io.BytesIO()
    foto.save(salida, "PNG")
    salida.seek(0)
    return send_file(salida, mimetype="image/png")
