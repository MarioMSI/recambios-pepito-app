# Varios agentes

Más agentes no es mejor. Es más caro y hay que juntar lo que traen. Compensa en tres casos.

| Caso | Por qué | Aquí |
|---|---|---|
| Hay que leer mucho para contestar poco | Lo leído no ensucia tu conversación | `.claude/agents/explorador.md`, con un modelo barato |
| Hace falta otra mirada | Quien escribió el código no ve sus fallos | `.claude/agents/revisor.md`, sin conocer la conversación |
| Dos tareas no se tocan | Van a la vez | Un worktree para cada una |

Con un solo agente basta cuando la tarea es una, los pasos dependen unos de otros o cabe en una sesión. O sea, casi siempre.

## En paralelo con worktrees

```bash
git worktree add ../pepito-correo -b f12-aviso-correo
git worktree add ../pepito-filtros -b f13-filtros
```

Una carpeta y una sesión para cada uno, con archivos distintos. Al terminar, `git worktree remove ../pepito-correo`.

La base de datos local está en `datos/`, dentro de cada carpeta, así que no la comparten. Los puertos sí. El segundo arranca con
`--port 8001` y con `PEPITO_API=http://127.0.0.1:8001` en la web.

## Pasarse el trabajo

Un archivo, no una conversación. El primero escribe con `/handoff` y el segundo empieza leyéndolo.
Sirve igual entre dos agentes, entre dos personas y entre hoy y el lunes. Hay uno de ejemplo en
[handoff](handoff/2026-12-28-mostrador.md).

## MCP o skill con una orden

Las dos dan al agente las mismas consultas. `backend/pepito/mcp_server.py` y `backend/pepito/cli.py` comparten el código.

```bash
uv run --project backend python scripts/comparar_mcp_cli.py
```

| | MCP | Skill con orden de terminal |
|---|---|---|
| Ocupa siempre, medido aquí | Unos 240 tokens | Unos 30 |
| Funciona en | Cualquier cliente MCP, también sin terminal | Agentes con terminal |
| Va mejor para | Servicios con sesión, permisos o de otra empresa | Lo que ya tienes en el repositorio |

La diferencia parece pequeña y se multiplica por cada servidor que instalas. Algunos clientes ya cargan las herramientas solo cuando hacen
falta, y entonces casi desaparece. Mide el tuyo.

## Cuánto cuesta el revisor

Haz la misma revisión en tu conversación y con el subagente. Apunta tokens y hallazgos. Lo normal es que el subagente gaste más en total y
deje tu conversación limpia. Si no encuentra nada que tú no vieras, en ese proyecto no compensa.

Un MCP o una skill de fuera es código de otra persona con tus permisos. Léelo antes, como cualquier dependencia.
