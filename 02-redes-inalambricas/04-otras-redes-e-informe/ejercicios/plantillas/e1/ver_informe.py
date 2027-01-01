"""Convierte informe.json en una página, informe.html, lista para leer o imprimir.

Uso: python ver_informe.py
"""

import json
from html import escape
from pathlib import Path

AQUI = Path(__file__).resolve().parent
COLORES = {"alto": "#b3261e", "medio": "#9a6700", "bajo": "#1a7f37"}


def texto(nombre):
    return json.loads((AQUI / nombre).read_text(encoding="utf-8-sig"))


informe, catalogo = texto("informe.json"), texto("catalogo.json")
fichas = ""
for n, h in enumerate(informe["hallazgos"], 1):
    color = COLORES.get(h["riesgo"], "#555")
    fichas += f"""
<section>
<h3>{n}. {escape(h["sistema"].replace("-", " ").capitalize())} <span style="background:{color}">riesgo {escape(h["riesgo"])}</span></h3>
<p>{escape(catalogo["vulnerabilidades"].get(h["vulnerabilidad"], "(vulnerabilidad sin rellenar)"))}</p>
<p><b>Evidencia.</b> <code>{escape(h["evidencia"])}</code></p>
<p><b>Por qué ese riesgo.</b> Probabilidad {escape(h["probabilidad"])} e impacto {escape(h["impacto"])}.</p>
<p><b>Qué hacer.</b> {escape(catalogo["medidas"].get(h["medida"], "(medida sin rellenar)"))}</p>
</section>"""
bien = "".join(f"<li>{escape(s.replace('-', ' ').capitalize())}</li>" for s in informe["sistemas_sin_hallazgos"])
(AQUI / "informe.html").write_text(f"""<!doctype html>
<html lang="es"><meta charset="utf-8"><title>Informe de la auditoría inalámbrica</title>
<style>body{{font:16px/1.5 system-ui,sans-serif;max-width:46rem;margin:2rem auto;padding:0 1rem;color:#1b1b1b;background:#fff}}
section{{border-top:1px solid #ccc;break-inside:avoid}}span{{color:#fff;font-size:.8rem;padding:.15rem .5rem;border-radius:1rem}}</style>
<h1>Informe de la auditoría inalámbrica</h1><p>Hospital Valdesol</p>
<h2>Resumen</h2><p>{escape(informe["resumen"])}</p>
<h2>Hallazgos</h2>{fichas}
<h2>Sistemas revisados sin hallazgos</h2><ul>{bien}</ul></html>
""", encoding="utf-8")
print("Creado informe.html: ábrelo con tu navegador.")
