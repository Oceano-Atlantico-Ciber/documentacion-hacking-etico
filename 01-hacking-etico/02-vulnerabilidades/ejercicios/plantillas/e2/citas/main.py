"""API de citas del hospital. Tiene seis fallos de seguridad a propósito: no la publiques en Internet.

GET  /salud
POST /sesion                       {"usuario", "clave"} -> {"token"}
GET  /medicos?especialidad=...     médicos de una especialidad, o todos
GET  /huecos?dias=7                días con hueco a partir de hoy
GET  /citas                        las citas del paciente que ha iniciado sesión
GET  /citas/{id}                   una cita
POST /citas                        {"medico", "fecha", "precio"} -> la cita creada
GET  /depuracion                   estado de la API
"""

import base64
import json
import sqlite3
from datetime import date, timedelta

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

with open("/datos/datos.json", encoding="utf-8") as f:
    datos = json.load(f)

bd = sqlite3.connect(":memory:", check_same_thread=False)
bd.row_factory = sqlite3.Row
bd.executescript("""
    CREATE TABLE pacientes (usuario TEXT PRIMARY KEY, clave TEXT);
    CREATE TABLE medicos (id INTEGER PRIMARY KEY, nombre TEXT, especialidad TEXT, precio INTEGER);
    CREATE TABLE citas (id INTEGER PRIMARY KEY, paciente TEXT, medico INTEGER, fecha TEXT, motivo TEXT, precio INTEGER);
    CREATE TABLE historias_clinicas (paciente TEXT, texto TEXT);
""")
bd.executemany("INSERT INTO pacientes VALUES (:usuario, :clave)", datos["pacientes"])
bd.executemany("INSERT INTO medicos VALUES (:id, :nombre, :especialidad, :precio)", datos["medicos"])
bd.executemany("INSERT INTO citas VALUES (:id, :paciente, :medico, :fecha, :motivo, :precio)", datos["citas"])
bd.executemany("INSERT INTO historias_clinicas VALUES (:paciente, :texto)", datos["historias_clinicas"])

app = FastAPI(title="Citas del hospital")


class Sesion(BaseModel):
    usuario: str
    clave: str


class NuevaCita(BaseModel):
    medico: int
    fecha: str
    precio: int | None = None


def paciente(authorization: str = Header(default="")) -> str:
    """El usuario del token, o 401."""
    try:
        usuario = base64.urlsafe_b64decode(authorization.removeprefix("Bearer ")).decode()
    except ValueError:
        raise HTTPException(401, "token no válido")
    if not bd.execute("SELECT 1 FROM pacientes WHERE usuario = ?", (usuario,)).fetchone():
        raise HTTPException(401, "token no válido")
    return usuario


@app.get("/salud")
def salud():
    return {"estado": "ok"}


@app.post("/sesion")
def sesion(s: Sesion):
    if not bd.execute("SELECT 1 FROM pacientes WHERE usuario = ? AND clave = ?", (s.usuario, s.clave)).fetchone():
        raise HTTPException(401, "usuario o clave incorrectos")
    return {"token": base64.urlsafe_b64encode(s.usuario.encode()).decode()}


@app.get("/medicos")
def medicos(especialidad: str | None = None):
    consulta = "SELECT id, nombre, especialidad, precio FROM medicos"
    if especialidad:
        consulta += f" WHERE especialidad = '{especialidad}'"
    return [dict(f) for f in bd.execute(consulta)]


@app.get("/huecos")
def huecos(dias: int = 7):
    return [str(date.today() + timedelta(days=n % 365)) for n in range(dias)]


@app.get("/citas")
def mis_citas(usuario: str = Depends(paciente)):
    return [dict(f) for f in bd.execute("SELECT * FROM citas WHERE paciente = ?", (usuario,))]


@app.get("/citas/{numero}")
def una_cita(numero: int, usuario: str = Depends(paciente)):
    cita = bd.execute("SELECT * FROM citas WHERE id = ?", (numero,)).fetchone()
    if not cita:
        raise HTTPException(404, "esa cita no existe")
    return dict(cita)


@app.post("/citas", status_code=201)
def crear_cita(nueva: NuevaCita, usuario: str = Depends(paciente)):
    medico = bd.execute("SELECT * FROM medicos WHERE id = ?", (nueva.medico,)).fetchone()
    if not medico:
        raise HTTPException(422, "ese médico no existe")
    precio = medico["precio"] if nueva.precio is None else nueva.precio
    numero = bd.execute("INSERT INTO citas (paciente, medico, fecha, motivo, precio) VALUES (?, ?, ?, 'revisión', ?)",
                        (usuario, nueva.medico, nueva.fecha, precio)).lastrowid
    return dict(bd.execute("SELECT * FROM citas WHERE id = ?", (numero,)).fetchone())


@app.get("/depuracion")
def depuracion():
    return {"tablas": [f["name"] for f in bd.execute("SELECT name FROM sqlite_master")],
            "configuracion": datos["configuracion"]}
