# Handoff de 2026-12-28, avisos del mostrador

**Tarea.** F07 del [backlog](../backlog.md), según la [spec de devoluciones](../specs/devoluciones.md).

**Dónde estamos.** El mostrador aprueba o rechaza con una nota y el cliente la lee en su chat. Funciona aunque siga hablando.

## Comprobado

| Qué | Con qué orden |
|---|---|
| Del chat al mostrador y vuelta | `uv run pytest -q tests/test_api.py -k mostrador` |
| Con PostgreSQL y reiniciando el grafo a mitad | `uv run pytest -q tests/test_postgres.py` |

## Sin comprobar

- Con un modelo real detrás. Solo se ha probado en modo aula.

## Decisiones tomadas y por qué

- El aviso se lee de la tabla de devoluciones y no se escribe en la conversación. Está en el [ADR 0003](../adr/0003-avisos-del-mostrador.md).

## Lo que no ha funcionado

- Dejar el grafo parado esperando al mostrador. El cliente no podía hablar de otra cosa mientras tanto.

## Siguiente paso

> Lee `docs/specs/devoluciones.md` y la fila F12 de `docs/backlog.md`. Escribe con `/spec` la spec ligera del aviso por correo.
> No programes nada hasta que la apruebe.
