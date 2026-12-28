# AGENTS.md

Contexto para cualquier agente que trabaje aquí. Corto a propósito, porque se carga en cada sesión.
Si algo solo hace falta a veces, va en `docs/` y aquí se enlaza.

## Qué es

Tienda de recambios con un asistente. `backend/` es FastAPI con LangGraph, `frontend/` es React con Vite.
Qué toca cada módulo, en `docs/mapa-del-codigo.md`. Léelo antes de buscar por todo el repositorio.

## Órdenes

| Para | Desde la raíz |
|---|---|
| Todo lo que exige el CI | `uv run --project backend python scripts/comprobar.py` |
| Tests del servidor | `cd backend && uv run pytest -q` |
| Un solo test | `cd backend && uv run pytest -q tests/test_devoluciones.py -k dev07` |
| Tests y tipos de la web | `cd frontend && pnpm test && pnpm typecheck` |

## Cómo se trabaja

1. Lee la spec de lo que vas a tocar (`docs/specs/`). Si el cambio la contradice, primero se cambia la spec.
2. Propón un plan corto y espera el visto bueno si afecta a datos, permisos o contratos.
3. Cambia lo mínimo. Un cambio, un motivo, un commit.
4. Pasa `scripts/comprobar.py`. Si algo falla y no es tuyo, dilo. No lo tapes.
5. Actualiza la documentación que has dejado vieja en el mismo commit.

## Convenciones

- Nombres, comentarios y commits en español. Los comentarios explican el porqué, no el qué.
- El dinero va en céntimos y en enteros. Las fechas, en UTC.
- Lo que entra por la API se valida en `backend/pepito/esquemas.py`. Más adentro ya se da por bueno.
- La identidad sale de la cookie firmada. Nunca de un argumento, del mensaje ni del modelo.
- Los precios y las existencias salen de la base de datos. Nunca del texto del RAG ni del modelo.
- Commits convencionales. `feat`, `fix`, `docs`, `test`, `refactor`, `chore`.

## No hagas esto

- Cambiar un test para que pase. Si crees que el test está mal, para y explica por qué contradice la spec.
- Leer o imprimir `.env`, claves o cookies.
- Dar al agente de la tienda una herramienta que mueva dinero o existencias.
- Tocar `seguridad/laboratorio/`. Tiene fallos a propósito y no forma parte de la aplicación.
- Añadir una dependencia sin decir qué aporta y qué alternativa sin ella has descartado.

## Lo que no se delega

Lo decide y lo firma una persona, aunque el agente lo prepare.

- Qué se construye y qué se deja fuera.
- El modelo de datos, los permisos y la tabla de `backend/pepito/agente/permisos.py`.
- La revisión final de una PR y el paso a producción.
- Lo que se le dice a un cliente cuando algo ha salido mal.
