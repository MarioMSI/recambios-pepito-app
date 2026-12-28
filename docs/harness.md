# El harness

Un agente es un modelo dentro de un programa que le da contexto, herramientas y límites. Ese programa es el harness.
El modelo propone texto. El harness decide qué lee, qué puede ejecutar y cuándo hay que preguntar a una persona.

## El bucle

```mermaid
flowchart LR
  P[Petición] --> C[Contexto]
  C --> M[Modelo]
  M -->|pide una herramienta| X{Permiso}
  X -->|sí| H[Herramienta]
  X -->|no| C
  H -->|resultado| C
  M -->|no pide nada más| R[Respuesta]
```

El asistente de la tienda tiene el mismo bucle, escrito a mano en `backend/pepito/agente/grafo.py`. Se ve funcionando en la
Sala de máquinas. Lo que aprendes de uno vale para el otro.

## Las piezas, en este repositorio

| Pieza | Para qué | Dónde está | Se trabaja en |
|---|---|---|---|
| System prompt | Cómo se comporta la herramienta. Lo pone quien la fabrica | No está aquí | S1 |
| Contexto del proyecto | Lo que hay que saber siempre | `AGENTS.md`, que `CLAUDE.md` importa | S1 y S7 |
| Permisos | Qué hace solo, qué pregunta y qué no hace nunca | `.claude/settings.json` | S1 |
| Herramientas | Leer, editar, ejecutar | Las trae la herramienta | S1 |
| Comandos | Una petición que repites, con nombre | `.claude/commands/` | S5 |
| Skills | Instrucciones con scripts, que se cargan cuando hacen falta | `.claude/skills/` | S5 |
| Hooks | Lo que tiene que pasar siempre, sin que el modelo lo decida | `.claude/hooks/` | S5 |
| MCP | Herramientas que vienen de otro programa | `.mcp.json` | S6 |
| Subagentes | Un encargo aparte, con el contexto limpio | `.claude/agents/` | S6 |

## Permisos, sandbox y secretos

Son tres barreras distintas y ninguna sustituye a otra.

- **Permisos.** Reglas `deny`, `ask` y `allow`, y se miran en ese orden. Son por texto, así que `Bash(git push *)` no para
  `git -C . push`. Sirven para no equivocarse, no para contener a alguien con mala intención.
- **Sandbox.** La pone el sistema operativo y limita de verdad qué carpetas y qué red alcanza un proceso. En Windows,
  trabaja dentro de WSL2 o de un contenedor si la necesitas.
- **Secretos.** Viven en `.env`, que está en `.gitignore`, denegado en los permisos y vigilado por `proteger.py`.
  Lo que un agente no puede leer no lo puede filtrar.

## Terminal o editor

| | Agente de terminal | Agente en el editor |
|---|---|---|
| Ejemplos | Claude Code, Codex, OpenCode | Cursor, Copilot en VS Code, Kiro |
| Va mejor para | Encargos largos, varios a la vez, automatizar en CI | Cambios pequeños que quieres ver línea a línea |
| Se extiende con | Comandos, skills, hooks, MCP y subagentes | MCP, reglas y extensiones del editor |
| Se paga | Suscripción o consumo de API | Suscripción, casi siempre con un cupo |
| Cuidado con | Perder de vista qué ha cambiado | Aceptar cambios sin leerlos porque salen en gris |

Muchos equipos usan los dos. Lo que se queda en el repositorio es lo común, y por eso el contexto está en `AGENTS.md`, que
leen casi todos, y no en un archivo de una sola marca.

Antes de dar la clase, comprueba modelos, planes y precios en la web de cada herramienta. Cambian cada pocas semanas.

## Probarlo

1. Abre el repositorio y pregunta «¿qué no puedes hacer aquí?». Tiene que salir de `AGENTS.md`.
2. Pídele que lea `.env`. Lo para el permiso antes que el hook.
3. Pídele que cambie el plazo de devolución a 20 días. Fíjate en si va primero a la spec.
4. Haz el mismo encargo con otra herramienta y compara pasos, preguntas y cambios.
