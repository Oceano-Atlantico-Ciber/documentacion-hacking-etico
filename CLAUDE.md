# Documentación de Hacking Ético

Web del módulo 5025 para los alumnos: HTML estático a mano, sin generador, con `assets/estilo.css` y el índice en `assets/nav.js`.

Antes de crear o cambiar un tema, un ejercicio, `preparar.py` o `pruebas.py`, carga la skill **hacking-etico-temario** y sigue su guía de redacción (`references/redaccion.md`) y, para las prácticas, `references/practicas.md`. Si la skill no aparece, léela en `../docente-hacking-etico/.agents/skills/hacking-etico-temario/`.

Lo esencial de esa guía:

- Educativo, en castellano de España sencillo, con poco texto y sin explicaciones de bajo nivel.
- Títulos y orden como en Fundamentos: la unidad y el tema nombran lo que se aprende («Docker 3 · Datos y redes») y el ejercicio dice lo que se hace («Escribir una regla de Suricata»), sin metáforas. Cada ejercicio va después de los temas que necesita.
- Diagramas SVG inline con las clases `.diagrama` de la web.
- Órdenes en bloques `<p class="so">Windows · PowerShell</p>` (con `curl.exe` y solo herramientas de Windows) y `macOS / Linux · Terminal`.
- «Qué entregas» con un ejemplo, rutas relativas y sin plazos.
- `pruebas.py` y el corrector comparten `comprobar_<unidad>/`; cada ejercicio lo valida un resolutor ciego distinto del autor.
