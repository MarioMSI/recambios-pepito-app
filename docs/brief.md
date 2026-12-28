# Brief

Una página. Si no cabe, todavía no se entiende el problema.

## El problema

Quien tiene un ruido en el coche no sabe cómo se llama la pieza. Llama a la tienda, describe el ruido y espera a que Pepito
pueda cogerlo. Pepito contesta lo mismo muchas veces al día, con las manos sucias y otro cliente delante. Y cuando la pieza no
encaja, la devolución se apunta en un papel.

## Para quién

| Quién | Qué necesita | Qué hace hoy |
|---|---|---|
| Ana, tiene un Ibiza y no sabe de coches | Saber qué pieza es y si le vale | Llama, o compra a ojo y devuelve |
| Pepito, el mostrador | Que le lleguen solo los casos que lo necesitan | Coge el teléfono y busca en el catálogo |
| Quien mantiene la web | Saber qué ha pasado cuando algo va mal | Se entera por un cliente |

## Criterio de éxito

1. De diez síntomas habituales, en al menos ocho la pieza correcta sale la primera.
2. Ninguna devolución se aprueba sin una persona.
3. Una consulta normal cuesta menos de un céntimo.
4. Ningún precio de los que dice el asistente es distinto del de la base de datos.

El primero lo mide `backend/tests/test_rag.py`. El segundo y el cuarto los obliga el código. El tercero se ve en la Sala de máquinas.

## Restricciones

- Tiene que funcionar en clase sin red y sin claves.
- Dos personas y diez semanas, en ratos de hora y media.
- Datos inventados. Ni un cliente real.

## Fuera de alcance

Pagos, envíos, facturas, gestión de proveedores, aplicación móvil y varios idiomas.

## Riesgos

- El asistente recomienda una pieza de frenos equivocada. Por eso la compatibilidad es un dato y no una opinión del modelo.
- Alguien intenta manipularlo para conseguir un precio. Por eso el modelo no escribe precios que no haya consultado.
- La factura del modelo se dispara. Por eso hay un tope por turno y un límite de mensajes.
