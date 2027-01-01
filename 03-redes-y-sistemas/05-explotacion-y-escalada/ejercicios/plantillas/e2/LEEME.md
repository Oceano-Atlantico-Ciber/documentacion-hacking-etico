# El servidor de historias del Hospital Valdesol

Un atacante ha entrado en el servidor con la cuenta `web`, la que usa la aplicación. Esa cuenta no puede leer las historias de los pacientes, pero el hospital sospecha que desde ella se puede llegar a administrador.

## Tu alcance

Solo el servidor de este laboratorio. Para demostrar que has llegado a administrador, lee `/root/prueba.txt`. No borres nada y deja los ficheros como estaban.

## Los tres caminos

El servidor tiene tres fallos de permisos, y cada uno basta para llegar a administrador:

- `sudo`: la cuenta `web` puede lanzar como administradora un programa que permite hacer más de lo que parece.
- `suid`: un programa del sistema se ejecuta siempre como administrador y no debería.
- `tarea`: el administrador lanza cada pocos segundos un guion que `web` puede cambiar.

## Lo que tiene que seguir funcionando

- `/usr/local/bin/@GUION@`, lanzado con la cuenta `web`. @PARA@
- El informe `/srv/informes/espacio.txt`, que se renueva cada pocos segundos.
- Que cada persona pueda cambiar su contraseña con `passwd`.
