# Vigilancia de la Wi-Fi del Hospital Valdesol

Esta noche, algunos equipos del hospital se han quedado sin Wi-Fi durante un rato. Un sensor estaba escuchando.

- `noche.jsonl`: lo que oyó el sensor, con una trama por línea. El segundo 0 son las 02:00:00.
- `autorizados.json`: los puntos de acceso que ha instalado el hospital, con su nombre, su BSSID y su canal.

El hospital quiere un programa que avise de estos ataques cuando vuelvan a pasar.

## Tu alcance en el laboratorio

- Red autorizada: `{nombre}`. Puedes lanzar contra ella el ataque de desconexión para comprobar tu detector.
- Cualquier otra red que oigas es de un vecino: no la toques.
