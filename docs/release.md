# Publicar una versión

Poner un número a un cambio es fácil. Decidir que un conjunto está listo es otra cosa, y es de una persona.

## El número

SemVer. `MAYOR.MENOR.PARCHE`.

| Commit | Sube | Ejemplo |
|---|---|---|
| `fix:` | Parche | 1.0.0 a 1.0.1 |
| `feat:` | Menor | 1.0.1 a 1.1.0 |
| `feat!:` o `BREAKING CHANGE` | Mayor | 1.1.0 a 2.0.0 |
| `docs:`, `test:`, `chore:` | Nada | |

## Los pasos

1. `uv run --project backend python scripts/version.py` enseña el número y las notas que saldrían.
2. Con `--aplicar` escribe el `CHANGELOG.md` y cambia el número. Lee las notas y reescríbelas para quien las va a leer.
3. PR, revisión y a `main`.
4. `git tag v1.1.0` y `git push origin v1.1.0`. Eso es publicar.
5. `.github/workflows/release.yml` pasa el CI, construye las imágenes, saca las notas y despliega en staging.
6. Alguien prueba en staging y aprueba el paso a producción en GitHub.
7. Se cuenta. Hay un [ejemplo](ejemplos/comunicado-release.md).

La imagen que llega a producción es la misma que se probó en staging. No se vuelve a construir.

## Staging y producción

| | Staging | Producción |
|---|---|---|
| Para qué | Equivocarse | No equivocarse |
| Datos | Inventados | Reales |
| Secretos | Suyos | Suyos, y no se ven desde staging |
| Averías y ataques | Se pueden encender | `backend/pepito/flags.py` lo impide |
| Llega | Solo | Con aprobación |

## Interruptores

Un interruptor separa desplegar de lanzar. El código llega apagado y se enciende cuando toca.

`devoluciones` es uno de verdad. Apágalo en la Sala de máquinas y el asistente deja de preparar devoluciones al momento, sin desplegar nada.
Cada cambio queda apuntado con su responsable. Un interruptor que lleva tres meses encendido se borra del código.

## Volver atrás

| Qué ha pasado | Qué se hace | Tarda |
|---|---|---|
| Falla una función con interruptor | Se apaga | Segundos |
| Falla la versión | Actions, Desplegar, producción, versión anterior | Un par de minutos |
| Hay datos mal escritos | Volver atrás no los arregla. Se para, se mira y se escribe una corrección | Lo que haga falta |

Se ensaya antes de necesitarlo. Despliega 1.0.1 en staging, vuelve a 1.0.0 y cronometra.
