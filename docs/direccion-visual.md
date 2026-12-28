# Dirección visual

## La idea

**Una rueda que se desmonta al bajar.** Neumático, llanta, disco, pinza, pastillas, buje y amortiguador se separan sobre el mismo eje, y cada
pieza que se para delante es una ficha del catálogo con su precio. Al final todo vuelve a encajar.

Es la tienda, que sabe qué pieza te falta. Y es el curso, una aplicación terminada que se desmonta en clase.

## Reglas

- Un protagonista 3D, y solo en la portada.
- El 3D se renderiza en Blender y se sirve como 120 fotogramas atados al scroll. El móvil tiene los suyos, en vertical.
- La primera imagen y el texto salen antes de pedir el resto.
- Con «reducir movimiento», la portada es una página normal con las mismas piezas.
- El movimiento explica algo, de dónde sale la pieza o por dónde va el agente. Si no, se quita.
- Tienda y mostrador son herramientas. Rápidas y sin efectos que estorben.

## Cada zona, un carácter

| Zona | Carácter | Qué se mueve |
|---|---|---|
| Portada | Amarillo de señal de lado a lado | La rueda, y después el papel de una devolución que se va rellenando |
| Tienda | Blanca. La foto de la pieza manda | Nada. El filtro se queda arriba |
| Pregunta | Blanca, con lo que ha mirado al lado | La respuesta, según se escribe |
| Mostrador | Mesa de trabajo, densa y ordenada | Lo que llega nuevo |
| Sala de máquinas | Cuadro de instrumentos, oscuro | El recorrido del agente, paso a paso |

Cada zona tiene un solo tema. No hay versión clara y oscura de lo mismo.

## Piezas

| | |
|---|---|
| Amarillo de señal | `#FFC21A`. Marca y lo que hay que mirar |
| Tinta | `#111113`. Texto y botones |
| Rojo | `#C81E0F`. Solo problemas |
| Titulares | Unbounded |
| Texto | Instrument Sans |

## Rehacer el 3D

`blender/rueda.py` saca los fotogramas y `blender/piezas.py` las fotos del catálogo. Hace falta Blender 5.

```bash
blender -b --factory-startup -P blender/rueda.py -- render/d d
```

## Comprobación

Nada visual se da por bueno sin verlo en Chrome de verdad, en 1440x900 y 390x844, sin desplazamiento horizontal ni errores en la consola.
`scripts/capturas.mjs` hace el recorrido entero.
