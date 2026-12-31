"""Lo común: el caso que se evalúa, el fallo que corta la comprobación y la comparación de textos."""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from pathlib import Path

import preparar as p


class Fallo(Exception):
    """Lo entregado no permite seguir comprobando este ejercicio."""


@dataclass(frozen=True)
class Caso:
    usuario: str
    raiz: Path  # el repositorio del alumno, extraído del commit evaluado (una copia)
    ej: str

    @property
    def carpeta(self) -> Path:
        return self.raiz / p.RAIZ / self.ej

    def fichero(self, nombre: str) -> Path:
        f = self.carpeta / nombre
        if not f.is_file():
            raise Fallo(f"falta {p.RAIZ}/{self.ej}/{nombre}")
        return f

    def leer(self, nombre: str) -> str:
        datos = self.fichero(nombre).read_bytes()
        codificacion = "utf-16" if datos[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
        return datos.decode(codificacion, "replace").replace("\r\n", "\n")


def normal(texto: str) -> str:
    """Minúsculas, sin tildes, sin marcas de Markdown y con un solo espacio entre palabras."""
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    for marca in "`*_":
        texto = texto.replace(marca, "")
    return " ".join(texto.lower().split())
