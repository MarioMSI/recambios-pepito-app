# Antes y después

El sexto entregable del TFM. Compara cómo se hacía con cómo se hace, con números si los hay y diciendo cuáles faltan.

## La tienda

| | Antes | Después |
|---|---|---|
| Saber qué pieza es | Llamar y describir el ruido | Escribirlo. En ocho de cada diez síntomas de prueba, como mínimo, la primera pieza es la buena |
| Saber si le vale al coche | Lo dice Pepito de memoria | Es un dato del catálogo, y si falta lo dice |
| Pedir una devolución | Un papel en el mostrador | Dos mensajes y un botón |
| Saber quién la aprobó | Preguntar | Mostrador, «Quién hizo qué» |
| Enterarse de un fallo | Llama un cliente | Alerta con su runbook |

El «antes» es el del caso, que es inventado. En tu proyecto, mide el de verdad **antes** de empezar. Después ya no se puede.

## Cómo se ha construido

| | |
|---|---|
| Funciona | Tests del servidor y de la web, diez mutaciones cazadas de diez y seis ataques parados de seis |
| Cuesta por consulta | 0,0045 $ estimados con modelo. Cero en modo aula |
| Coste real con modelo | Sin medir. Se rellena en la sesión 19 con la Sala de máquinas |
| Horas de trabajo | Sin medir |

## Lo que la IA no ha mejorado

- Decidir qué se queda fuera ha costado lo mismo que siempre.
- Hay más código que revisar, y revisarlo es ahora lo que más tiempo se lleva.
- Los fallos se leen bien. El del [precio inventado](postmortem/2026-12-27-precio-inventado.md) pasaba los tests.
