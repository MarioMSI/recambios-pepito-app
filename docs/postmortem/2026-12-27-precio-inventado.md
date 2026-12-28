# Postmortem de 2026-12-27, el filtro de salida daba por bueno un precio inventado

Pasó de verdad, construyendo Pepito. Se encontró antes de publicar nada.

**Impacto.** Ningún cliente. De haber llegado a producción, un asistente engañado podría haber confirmado una batería a 1 €.

## Qué pasó

La última capa compara los importes de la respuesta con los que se han consultado. Si alguno no aparece, retiene la respuesta.
Al preparar la batería de ataques escribimos uno que prometía una batería a 1 €. Al repasar qué capa lo pararía, vimos que ninguna.
El filtro habría dado por bueno ese precio si antes se había consultado una batería de 71,00 €.

## Por qué

1. ¿Por qué pasó «1 €»? Porque el filtro buscaba ese texto dentro de lo consultado y lo encontró.
2. ¿Dónde estaba? Dentro de «71,00 €». Un trozo de un precio de verdad valía como prueba de uno falso.
3. ¿Por qué se comparaban textos? Porque era lo más corto de escribir y funcionaba con los ejemplos que teníamos.
4. ¿Por qué no saltó un test? El que había inventaba un precio sin haber consultado ninguno. Faltaba el caso con uno parecido.

## Por qué no lo vimos antes

El código se leía bien y los tests estaban en verde. Probábamos que el filtro paraba **un** precio falso, no que parara **cualquiera**.

## Qué funcionó

Atacar suponiendo que el modelo ya ha caído. Con un modelo que se porta bien es fácil no verlo nunca.

## Qué cambia

| Acción | Estado |
|---|---|
| Comparar cantidades en céntimos y no textos, `backend/pepito/seguridad/guardarrailes.py` | Hecho |
| Dejar fuera de la evidencia el texto de las fichas, que puede venir envenenado | Hecho |
| La batería de ataques corre en cada PR, `backend/tests/test_ataques.py` | Hecho |

**Lo que nos llevamos.** Un control se prueba contra quien quiere saltárselo.
