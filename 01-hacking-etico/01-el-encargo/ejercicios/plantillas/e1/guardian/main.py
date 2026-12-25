"""El guardián del alcance: dice si una acción de la auditoría está permitida y por qué.

Lee el alcance de /datos/alcance.json. El corrector lo arranca también con alcances de otros clientes, así que
no escribas aquí ninguna dirección, fecha ni hora de tu encargo: todo sale del fichero.
"""

import json

from fastapi import FastAPI
from pydantic import BaseModel

with open("/datos/alcance.json", encoding="utf-8") as f:
    alcance = json.load(f)

app = FastAPI(title="Guardián del alcance")


class Consulta(BaseModel):
    ip: str
    momento: str  # 2027-02-03T23:30
    tecnica: str


@app.get("/salud")
def salud():
    return {"estado": "ok"}


@app.post("/comprobar")
def comprobar(consulta: Consulta):
    # Completa: aplica las cinco reglas del enunciado, en su orden, y responde con el motivo.
    # Los módulos ipaddress y datetime de Python ya saben comparar direcciones, redes, fechas y horas.
    return {"permitido": False, "motivo": "fuera_de_alcance"}
