# Trazabilidad

Quién hizo qué, con ayuda de quién y quién respondió por ello. Hay dos historias y se guardan en sitios distintos.

| | El código | La tienda |
|---|---|---|
| Quién actúa | Un agente de programación | El asistente de Pepito |
| Dónde queda | En los commits, con `Co-Authored-By` | En la tabla de auditoría |
| Quién responde | Quien hace el commit. Si toca algo delicado, además `Aprobado-por` | Quien confirma o aprueba |
| Dónde se ve | En la PR | Mostrador, «Quién hizo qué» |

```bash
uv run --project backend python scripts/trazabilidad.py
```

Saca las dos tablas juntas. Es lo que se adjunta en una entrega.

## Qué se guarda de cada sesión con un agente

- El handoff, en `docs/handoff/`. Es el resumen que ha leído una persona.
- La decisión, si la hubo, en `DECISIONS.md` o en un ADR.
- La conversación entera **no**. Puede llevar datos o secretos y nadie la va a leer.

## Lo que esto no demuestra

Que haya un nombre no quiere decir que esa persona lo revisara. Por eso la plantilla de PR pregunta qué has leído línea a línea.
