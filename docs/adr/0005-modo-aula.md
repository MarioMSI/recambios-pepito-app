# ADR 0005. Un cerebro de reglas como respaldo

**Estado.** Aceptada, 2026-12-26.

## Contexto

En una clase en directo la red falla, las claves caducan y un modelo contesta distinto cada vez.

## Decisión

`backend/pepito/llm/aula.py` cumple el mismo contrato que un modelo, pero decide con palabras clave y contesta con plantillas.
Es el valor por defecto, el respaldo cuando una API falla y lo que usan casi todos los tests.

La pantalla lo dice siempre. Nadie tiene que creer que está hablando con un modelo cuando no es así.

## Consecuencias

- Se puede dar la clase entera sin red y sin gastar.
- Los tests son rápidos y siempre dan lo mismo.
- No entiende lo que no se le ha previsto. Para ver de lo que es capaz un modelo hay que ponerle una clave.
- Si contesta el respaldo, queda apuntado y salta una alerta cuando pasa a menudo.
