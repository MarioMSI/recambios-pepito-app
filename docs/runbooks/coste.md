# Coste alto

**Qué nota el cliente.** Nada. Lo notas tú a fin de mes.

## Comprobar

1. Sala de máquinas. ¿Es la media lo que ha subido o hay más mensajes?
2. En un mensaje caro, ¿en qué paso se van los tokens?

| Lo que se ve | Causa probable |
|---|---|
| Decidir gasta mucho | Se está usando el modelo potente para todo |
| La entrada crece mensaje a mensaje | Se manda demasiado historial |
| Cuatro pasos en casi todos | El agente da vueltas |
| Muchos mensajes de una persona | Alguien abusa |

## Arreglar

1. Lo urgente. Bajar `PEPITO_COSTE_MAXIMO_TURNO_USD` y reiniciar la API.
2. Lo grave. Pasar a `PEPITO_PROVEEDOR=aula`, que cuesta cero, y pensar con calma.
3. La causa. Revisar el reparto en `backend/pepito/llm/router.py`.

Pon también un límite de gasto en la web del proveedor. Es el único que funciona aunque nuestro código falle.

## Ha terminado cuando

La media vuelve a la mitad del tope o menos, y sabes qué la subió.
