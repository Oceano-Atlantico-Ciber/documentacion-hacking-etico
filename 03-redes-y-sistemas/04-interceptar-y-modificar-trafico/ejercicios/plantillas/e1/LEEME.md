# Tráfico sin cifrar en la red del Hospital Valdesol

El hospital ha grabado un rato de tráfico de su red de oficinas y te ha dado permiso para revisarlo. Está en `captura.pcap`, que aparece en esta carpeta al arrancar el laboratorio.

Quiere saber qué usuarios y claves se pueden leer con solo escuchar, para cambiar esas claves y cifrar esos servicios.

## Qué cuenta como hallazgo

- Un usuario y su clave enviados en un formulario web, en la cabecera `Authorization: Basic` o por FTP.
- Si la misma pareja aparece varias veces en el mismo servidor, apúntala una sola vez.
- La cuenta `anonymous` de FTP no cuenta: es pública y no tiene una clave de verdad.

No pruebes las claves que encuentres en ningún sitio y no subas la captura a ninguna web.
