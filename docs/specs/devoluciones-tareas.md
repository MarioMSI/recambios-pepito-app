# Tareas de la spec de devoluciones

Cada tarea cabe en una sesión, se puede enseñar y dice qué criterios cierra. En ese orden.

| Nº | Tarea | Cierra | Archivos | Hecha cuando |
|---|---|---|---|---|
| 1 | Reglas sin base de datos | DEV-01 a DEV-04 | `backend/pepito/devoluciones/reglas.py` | Se prueban sin levantar nada |
| 2 | Tabla y solicitud | DEV-05, DEV-06, DEV-08 | `backend/pepito/modelos.py`, `backend/pepito/devoluciones/servicio.py` | Pedir dos veces da la misma |
| 3 | Resolver en el mostrador | DEV-09, DEV-10 | `backend/pepito/devoluciones/servicio.py`, `backend/pepito/api.py` | Vuelven las existencias y queda el nombre |
| 4 | Que el asistente la prepare y pregunte | DEV-05 | `backend/pepito/agente/grafo.py`, `backend/pepito/agente/herramientas.py` | Sin el sí del cliente no se escribe nada |
| 5 | Pantalla del chat | | `frontend/src/paginas/pregunta.tsx` | Ana confirma con un botón |
| 6 | Pantalla del mostrador | | `frontend/src/paginas/mostrador.tsx` | Pepito aprueba con nota y Ana la lee |
| 7 | Cambio 001, eléctricas sin caja | DEV-07 | Los de la tarea 1 | El aviso llega al mostrador |

## Cómo se le pide al agente

> Lee `docs/specs/devoluciones.md` y haz solo la tarea 2. Los criterios que cierra tienen que quedar con un test cada uno.
> Si algo de la spec no se puede cumplir tal cual, para y dímelo antes de programar.

Al acabar, se repasa la tabla de criterios uno a uno con la aplicación delante. Lo que no cuadre se apunta como desviación, con la
decisión de cambiar el código o cambiar la spec.
