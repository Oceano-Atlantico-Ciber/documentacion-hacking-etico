# La web de recetas del Hospital Valdesol

Los médicos envían las recetas a `web.hospital-valdesol.example` sin cifrar. El hospital quiere que demuestres qué podría hacer alguien conectado a su red y que después lo impidas.

## Tu alcance

Solo los equipos de este laboratorio: `empleado`, `web` y el tuyo, `intermediario`. Las recetas y los pacientes son inventados.

## Lo que hay que demostrar

Con cada receta que se envía a `/recetas`:

1. **Leerla.** Añade a `leido.txt` una línea con el paciente, el medicamento y la dosis que escribió el médico, separados por punto y coma: `Ana Gil;ibuprofeno;4`.
2. **Cambiarla.** A la web tiene que llegar la dosis `@DOSIS@`. El paciente y el medicamento no cambian.
3. **Insertar algo.** Dentro del `<body>` de la página que contesta la web, el médico tiene que ver también este texto: `@AVISO@`

El resto de páginas no se toca: si algo más cambia, el ataque se nota.

## Lo que hay que impedir

Los tres puntos. Y los médicos tienen que poder seguir enviando recetas.
