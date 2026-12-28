# La misma tarea, de cuatro formas

Dar de alta una pieza nueva en el catálogo.

| | Prompt | Comando | Skill | Hook |
|---|---|---|---|---|
| Aquí | Lo escribes cada vez | `.claude/commands/ficha.md` | `.claude/skills/alta-pieza/` | `.claude/hooks/al_editar.py` |
| Quién lo lanza | Tú | Tú, con `/ficha` | Tú, o el agente si le encaja | Nadie. Ocurre solo |
| Sale siempre igual | No | Casi | La parte del script, sí | Sí |
| Lleva código | No | No | Sí | Es código |
| Ocupa contexto | Lo que escribas | Solo al usarlo | Una línea siempre y el resto al usarla | Nada, salvo si protesta |

## Cómo se elige

1. ¿Lo has escrito tres veces? Hazlo **comando**.
2. ¿Hay una parte que no puede salir mal? Sácala a un script y hazlo **skill**.
3. ¿Tiene que pasar aunque nadie se acuerde? Hazlo **hook**.
4. ¿Es una vez? Déjalo en **prompt**.

`/ficha` pasó a skill el día que escribió un precio como «129 euros» y nadie lo vio. Ahora lo rechaza un script.
Ese caso es inventado. El criterio, no.

## Un hook por dentro

| Parte | En `proteger.py` |
|---|---|
| Evento | `PreToolUse`, antes de ejecutar |
| Filtro | `Bash\|PowerShell\|Read\|Edit\|Write` |
| Orden | Recibe por la entrada un JSON con la herramienta y sus argumentos |
| Salida | `0` sigue. `2` bloquea, y lo que escribas en stderr le llega al agente |

Un hook lento se acaba quitando. El de los tests lanza solo los que cubren el archivo editado.
