# Tests

Un test sirve si falla cuando el código está mal. Todo lo demás viene detrás.

## Qué se prueba y dónde

| Capa | Archivo | Qué garantiza |
|---|---|---|
| Reglas y casos de uso | `backend/tests/test_devoluciones.py` | Un test por criterio de la spec, con su código en el nombre |
| Buscador | `backend/tests/test_rag.py` | Encuentra, descarta y sabe decir que no sabe |
| Agente entero | `backend/tests/test_agente.py` | El recorrido, con modelos falsos que se equivocan |
| Seguridad del agente | `backend/tests/test_ataques.py` | Con defensas no entra nada. Sin ellas aguantan los permisos |
| Llamadas al modelo | `backend/tests/test_modelo_remoto.py` | Qué se le envía, con snapshots, y cuánto cuesta |
| API | `backend/tests/test_api.py` | Del chat al mostrador y vuelta, y quién puede hacer qué |
| PostgreSQL | `backend/tests/test_postgres.py` | Lo que SQLite no ve. Corre en el CI |
| Kit del agente | `backend/tests/test_kit.py` | Que los hooks bloquean y que la documentación cuadra |
| Web | `frontend/src/api.test.ts`, `frontend/src/pantallas.test.tsx` | Eventos partidos por la red y pantallas con condiciones |

## Qué no se prueba

- Que React pinta o que FastAPI enruta. Ya lo prueban ellos.
- El texto exacto que escribe un modelo. Cambia cada vez. Se prueba lo que no puede decir.
- El aspecto. Se mira con `scripts/capturas.mjs`, en móvil y en escritorio.

## TDD con un agente

1. **Rojo.** Pide solo el test, con el código del criterio. Lánzalo y mira que falla por lo que tiene que fallar.
2. **Verde.** Pide el código mínimo y di que el test no se toca.
3. **Refactor.** Con todo en verde, pide limpiar. Los tests tampoco se tocan.

Haz commit del test antes de pedir el código. Si el agente lo cambia, sale en el diff.

## Cómo hace trampa un agente

| Trampa | Cómo se ve |
|---|---|
| Cambia el test para que pase | El test y el código cambian en el mismo diff |
| Escribe el caso en el código, `if pedido == "PP-1001"` | Datos del test dentro del código |
| Comprueba que no es `None` y ya | La aserción pasaría con cualquier valor |
| Simula justo lo que había que probar | El test sigue verde si borras la función |
| Marca el test para que se salte | Aparece `skip` o baja el número de tests |
| Se traga el error | Un `except` que no hace nada |

La prueba definitiva es romper el código. `uv run --project backend python scripts/mutar.py` lo rompe de diez formas, y los tests
tienen que cazar las diez.

## Tests para código que ya existe

1. Escribe un test con lo que hace hoy, aunque esté mal. Es una foto, no una opinión.
2. Rompe el código a mano y comprueba que la foto salta.
3. Ahora ya puedes cambiarlo.

## Código que llama a un modelo

- **Un modelo falso** que siempre contesta lo mismo prueba lo tuyo. Qué haces si propone una barbaridad, si tarda o si se cae.
- **Un snapshot** de lo que se envía convierte un cambio de prompt en algo que se revisa. Para aceptarlo,
  `ACTUALIZAR_SNAPSHOTS=1 uv run pytest tests/test_modelo_remoto.py` y se mira el diff.
- **Nunca** una llamada real en el CI. Cuesta, falla y no siempre da lo mismo.
