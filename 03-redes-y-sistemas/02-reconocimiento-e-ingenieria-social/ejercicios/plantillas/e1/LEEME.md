# Qué se puede saber del Hospital Valdesol sin tocar sus equipos

## Tu alcance

- El dominio `{dominio}` y sus subdominios.
- Solo fuentes públicas: el DNS, el buscador de certificados y las copias guardadas del buscador. No te conectes a ningún equipo del hospital.
- De las personas, apunta solo la dirección de correo del hospital.

## Quién envía correos en nombre del hospital

Solo dos sitios envían correos con direcciones de `{dominio}`:

- El servidor de correo del hospital, que es el que recibe también los correos.
- El servicio que manda las citas, `{proveedor}`. Ese servicio publica su propio registro SPF en `{proveedor}`.

Ningún otro equipo ni ningún subdominio envía correos. El hospital quiere que los falsos se **rechacen**, no que acaben en la carpeta de spam.
