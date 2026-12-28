# El modelo falla

**Qué nota el cliente.** Casi nada. Contesta el modo aula, que entiende menos.

## Comprobar

1. Sala de máquinas, un mensaje reciente. ¿Decidir dice que ha entrado el respaldo?
2. La página de estado del proveedor.
3. Si el estado está bien, la clave. Las de clase caducan a propósito. `docker compose logs api --tail 50` y busca `401` o `429`.

## Arreglar

| Causa | Qué hacer |
|---|---|
| El proveedor está caído | Cambiar `PEPITO_PROVEEDOR` al otro y reiniciar la API. Si no hay otro, dejarlo. El respaldo aguanta |
| Clave caducada | Crear una nueva, ponerla en el `.env` del servidor y reiniciar |
| Sin saldo o sin cupo | Subir el límite o pasar a `aula` hasta mañana |
| Está encendida la avería simulada | Apagarla |

## Ha terminado cuando

Tres mensajes seguidos sin respaldo.
