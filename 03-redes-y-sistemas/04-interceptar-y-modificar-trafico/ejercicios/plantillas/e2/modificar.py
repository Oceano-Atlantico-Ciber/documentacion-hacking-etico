"""Lee y cambia lo que el empleado y la web se dicen. Lo ejecuta mitmproxy desde atacar.sh."""

DOSIS_FALSA = "@DOSIS@"
AVISO = "@AVISO@"


def request(flow):
    """Se ejecuta con cada petición del empleado, antes de que llegue a la web."""
    # Completa: si es una receta, apunta en leido.txt lo que ha escrito el empleado y cambia la dosis.


def response(flow):
    """Se ejecuta con cada respuesta de la web, antes de que llegue al empleado."""
    # Completa: si es la respuesta a una receta, inserta el aviso en la página.
