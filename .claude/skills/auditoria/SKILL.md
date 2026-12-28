---
name: auditoria
description: Audita la seguridad del código con herramientas y con lectura guiada por OWASP Top 10 2025. Úsala antes de una release, cuando se toque seguridad, sesión o permisos, o cuando pidan una auditoría.
context: fork
allowed-tools: Read, Grep, Glob, Bash(uv run --project backend python .claude/skills/auditoria/scripts/auditar.py *)
---

# Auditoría de seguridad

Solo lees e informas. No corriges nada en esta pasada, porque quien audita no debe ser quien arregla.

1. Lanza las herramientas. Encuentran lo mecánico (secretos, dependencias, patrones peligrosos).

```bash
uv run --project backend python .claude/skills/auditoria/scripts/auditar.py
```

2. Lee lo que las herramientas no ven. Un fallo de autorización es código correcto que hace lo que no debe.

| Categoría | Qué mirar aquí |
|---|---|
| A01 Control de acceso | Cada ruta de `api.py`. ¿Filtra por el usuario de la sesión? ¿Da pistas de que algo ajeno existe? |
| A02 Configuración | `config.py`, `compose.prod.yaml`, cabeceras de `frontend/nginx.conf` |
| A03 Cadena de suministro | `uv.lock`, `pnpm-lock.yaml`, acciones de GitHub, servidores MCP y skills de terceros |
| A05 Inyección | SQL con texto pegado, HTML sin escapar, órdenes de sistema con datos del usuario |
| A07 Autenticación | `seguridad/sesion.py`. Firma, caducidad y comparación en tiempo constante |
| A10 Errores | `except` que deja pasar en vez de cerrar. Mensajes con detalles internos |

3. Para cada hallazgo da archivo y línea, cómo se explota paso a paso y qué consigue el atacante.
   Si no puedes describir el ataque, no es un hallazgo. Ponlo en «Dudas».
4. Ordena por gravedad. Crítico es que se puede explotar hoy y expone datos o dinero de otros.

Acaba con lo que no has podido comprobar.
