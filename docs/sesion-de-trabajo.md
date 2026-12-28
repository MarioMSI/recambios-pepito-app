# Una sesión de trabajo con el agente

Una tarea del backlog, una sesión. Si no cabe, la tarea era demasiado grande.

| Fase | Qué haces tú | Qué hace el agente | Cuándo se pasa a la siguiente |
|---|---|---|---|
| 1. Cargar contexto | Dices qué tarea y qué archivos | Lee la spec, el handoff anterior y el mapa | Te resume el encargo y acierta |
| 2. Planificar | Preguntas y recortas | Propone pasos y cómo comprobará cada uno | Apruebas el plan |
| 3. Ejecutar | Miras los cambios según salen | Un paso cada vez, con sus tests | Todos los pasos hechos |
| 4. Verificar | Lo pruebas con tus manos | Lanza `scripts/comprobar.py` | Cumple el criterio de aceptación |
| 5. Cerrar | Lees el diff y haces el commit | Escribe el handoff con `/handoff` | Otra sesión podría seguir sin ti |

## Qué llena la ventana de contexto

De más a menos. Salidas largas de órdenes, archivos enteros leídos «por si acaso», intentos fallidos, definiciones de MCP
que no usas y, al final, lo que has escrito tú.

- Señala archivos y líneas. «Mira `backend/pepito/devoluciones/reglas.py`» cuesta mucho menos que «mira cómo van las devoluciones».
- Manda a un subagente lo que exige abrir veinte archivos para sacar una conclusión.
- Recorta las salidas. `pytest -q` y no `pytest -vv`.

## Señales de que se ha degradado

- Vuelve a proponer algo que ya descartaste.
- Lee otra vez un archivo que acaba de leer.
- Se olvida de una convención de `AGENTS.md` que antes respetaba.
- Arregla un fallo y rompe el anterior.

Con una, avisa. Con dos, empieza de cero.

## Compactar o empezar limpio

| Compactar | Empezar limpio con handoff |
|---|---|
| Sigues en la misma tarea y va bien | Cambias de tarea |
| Hay detalles recientes que aún importan | Llevas tres intentos fallidos con lo mismo |
| | El resumen arrastraría ideas ya descartadas |

El handoff gana casi siempre, porque lo has leído tú. Una compactación la escribe el modelo y no sabes qué se ha dejado.
