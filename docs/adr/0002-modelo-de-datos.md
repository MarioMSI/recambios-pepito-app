# ADR 0002. El modelo de datos

**Estado.** Aceptada, 2026-12-26.

## Contexto

Cambiar una pantalla cuesta una tarde. Cambiar cómo se guarda el dinero, con pedidos dentro, cuesta semanas.
Esto se decide antes de escribir la primera ruta.

## Decisión

| Decisión | Por qué |
|---|---|
| El dinero va en céntimos y en enteros | Con decimales, 0,1 + 0,2 no es 0,3 |
| La línea del pedido guarda el precio de ese día | Si mañana sube, la devolución no puede cambiar de importe |
| Una sola devolución por línea, con índice único | Pedirla dos veces no la duplica, aunque lleguen a la vez |
| Las existencias no bajan de cero, con una restricción | La base de datos lo impide aunque el código se equivoque |
| Las fichas viejas se marcan como retiradas y no se borran | El buscador puede explicar por qué las descarta |
| Precio y existencias no van en el texto del RAG | Cambian a diario y el texto se quedaría mintiendo |
| Las fechas van en UTC | El plazo de 14 días no depende de la zona horaria |
| Cada turno del agente guarda sus pasos en JSON | Se leen enteros y nunca se buscan por dentro |

## Consecuencias

- No hay migraciones todavía. Las tablas se crean al arrancar. Antes de tener datos que conservar hay que añadir Alembic.
- Una devolución rechazada no se puede volver a pedir desde la web. Es lo que queremos. La reabre una persona.
