# Revisión de los sistemas inalámbricos del Hospital Valdesol

Otro equipo ya ha hecho las pruebas y ha dejado sus notas en `evidencias/`, un fichero por sistema. El hospital te pide el informe.

## Tu alcance

El informe solo puede hablar de estos sistemas:

{alcance}

En `evidencias/` hay notas de un sistema que no es del hospital. No lo incluyas en el informe.

## Probabilidad

| Valor | Cuándo |
|---|---|
| `alta` | Se puede atacar desde fuera del edificio |
| `media` | Hay que estar dentro, en una zona abierta al público |
| `baja` | Hay que estar dentro, en una zona solo para el personal |

## Impacto

| Valor | Cuándo |
|---|---|
| `alto` | Afecta a la salud de los pacientes o a sus datos |
| `medio` | Permite entrar en zonas cerradas o para un servicio |
| `bajo` | Solo causa molestias, o no revela nada delicado |

## Riesgo

| | Impacto `bajo` | Impacto `medio` | Impacto `alto` |
|---|---|---|---|
| Probabilidad `alta` | `medio` | `alto` | `alto` |
| Probabilidad `media` | `bajo` | `medio` | `alto` |
| Probabilidad `baja` | `bajo` | `bajo` | `medio` |
