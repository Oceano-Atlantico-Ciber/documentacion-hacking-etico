# Revisión del servidor {nombre}

El Hospital Valdesol quiere saber cómo están sus servidores Linux antes de la auditoría.

## Tu alcance

- Solo este servidor, `{nombre}`.
- Entras con la cuenta `auditor`, que no es de administrador.
- Puedes leer, pero no cambiar nada.

## Qué quiere saber el hospital

1. Qué dirección IP tiene.
2. Qué puertos TCP se pueden usar desde la red. Los que solo atienden al propio servidor no cuentan.
3. Qué usuarios pueden abrir una terminal.
4. Qué ficheros de `/etc`, `/opt` y `/srv` puede cambiar cualquier usuario. Las carpetas no cuentan.

El hospital tiene más servidores, así que tu guion tiene que servir para todos.
