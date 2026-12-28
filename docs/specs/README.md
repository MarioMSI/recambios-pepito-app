# Specs

Una spec dice qué tiene que pasar y cómo se comprueba. No dice cómo se programa.
Es mejor contexto que un prompt largo porque no se pierde al cerrar la sesión y la pueden leer dos agentes y tres personas.

## ¿Hace falta?

| Situación | Qué se escribe |
|---|---|
| Se explica en una frase y se ve si está bien | Nada. Pídelo |
| Una pantalla o una ruta, sin datos delicados | Ligera. Objetivo, criterios y fuera de alcance, en media página |
| Toca dinero, permisos o datos, o la harán varias manos | Completa, como [devoluciones](devoluciones.md) |

Si la spec es más larga que el código, sobraba.

## Cómo se escribe

1. **El agente pregunta.** Con `/spec` y como mucho cinco preguntas, cada una con su propuesta.
2. **Borrador.** Cada criterio con su código, comprobable y con lo que pasa si no se cumple.
3. **La persona revisa.** Busca palabras como «rápido», «normal» o «adecuado». Donde aparecen, falta un número.

## Cómo se mantiene

El cambio de requisito entra primero en la spec y después en el código. Está hecho una vez, entero, en
[el cambio 001](cambios/001-pieza-electrica.md).

`scripts/comprobar_docs.py` falla si un criterio no tiene test. Así se nota cuando spec y código se separan.

- [devoluciones.md](devoluciones.md), la función principal
- [devoluciones-tareas.md](devoluciones-tareas.md), la spec partida en tareas
- [frameworks.md](frameworks.md), OpenSpec, Spec Kit y Kiro
