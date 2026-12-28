# Cambio 001. Pieza eléctrica sin su caja

**Pide.** El mostrador. **Estado.** Aplicado.

## Qué pasa hoy

La spec dice que sin embalaje no se admite. Pero las cajas de las baterías se rompen al abrirlas y a Pepito le llegan clientes con una
batería sin estrenar. Las prueba en un minuto y se pueden volver a vender.

## Qué cambia

| Antes | Después |
|---|---|
| DEV-04. Sin embalaje no se admite | DEV-04. Sin embalaje no se admite, **salvo DEV-07** |
| No existía | DEV-07. Una eléctrica sin montar y sin caja se admite con aviso de probarla |

No cambia nada más. Una eléctrica montada sigue sin admitirse, y una pieza que no es eléctrica sigue necesitando su caja.

## En qué orden

1. Se cambia la spec y se aprueba.
2. Se escribe el test de DEV-07. Tiene que fallar.
3. Se cambia `backend/pepito/devoluciones/reglas.py` hasta que pase, sin tocar los demás tests.
4. Se comprueba que el aviso llega a la pantalla del mostrador.

## Cómo se detecta que spec y código se han separado

- Un criterio sin test. Lo ve `scripts/comprobar_docs.py`.
- Un `if` en las reglas que ningún criterio explica. Lo ve quien revisa.
- Una respuesta de la tienda que la spec no contempla. Lo cuenta el mostrador.
