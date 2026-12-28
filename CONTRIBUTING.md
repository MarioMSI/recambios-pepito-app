# Cómo trabajamos

Vale igual para personas y para agentes. Lo que solo necesita el agente está en [AGENTS.md](AGENTS.md).

## Ramas

- `main` siempre se puede desplegar. No se empuja directamente.
- Una rama por tarea, con su id. `f12-aviso-correo`.
- Si varias personas tienen un agente trabajando, cada una en su worktree. Dos agentes en la misma carpeta se pisan.

```bash
git worktree add ../pepito-f12 -b f12-aviso-correo
```

## Reparto

Se reparte por módulos y no por capas. Quien coge F12 lleva su tabla, su ruta y su pantalla.
Antes de empezar, apunta tu nombre en la tarea. Si dos tareas tocan `backend/pepito/modelos.py`, van una detrás de otra.

## Commits

Convencionales y en español. El número de versión y el changelog salen de ellos.

```text
feat(devoluciones): admite eléctricas sin caja con aviso

El mostrador las prueba antes de aprobar. Cambio 001 de la spec.

Co-Authored-By: Claude <noreply@anthropic.com>
Aprobado-por: Nombre Apellido
```

- La primera línea completa la frase «este commit…». El cuerpo explica el porqué.
- Si lo ha escrito un agente, se dice con `Co-Authored-By`. Quien hace el commit responde por él.
- `Aprobado-por` es obligatorio si toca datos, permisos, dinero o secretos.

## Pull requests

1. Pasa `scripts/comprobar.py` y rellena la plantilla.
2. Pequeña. Si tiene más de 400 líneas sin contar tests, pártela.
3. El agente comenta primero. Después revisa una persona con la [lista](docs/checklist-pr.md).
4. Fusiona quien la abrió, cuando esté aprobada y en verde.

## Asíncrono por defecto

Un mensaje se tiene que entender sin conocer la conversación. Qué pasa, qué has probado, qué necesitas y para cuándo.
