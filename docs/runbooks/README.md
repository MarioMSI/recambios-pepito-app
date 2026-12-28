# Runbooks

Qué hacer cuando salta una alerta, a las tres de la mañana y sin haber escrito el código. Una página cada uno.

| Alerta | Salta cuando, con tres mensajes o más en 24 horas | Runbook |
|---|---|---|
| El modelo falla | Más del 20 % ha usado el respaldo | [modelo-caido](modelo-caido.md) |
| Va lento | El p95 pasa de 6 s, o buscar pasa de 1,5 s | [lentitud](lentitud.md) |
| Decisiones inválidas | Tres o más llamadas rechazadas | [decisiones-invalidas](decisiones-invalidas.md) |
| Coste alto | La media por mensaje pasa de la mitad del tope | [coste](coste.md) |

Están en `backend/pepito/observabilidad/alertas.py`. Una alerta sin runbook no se añade.

## Simulacro

1. Alguien enciende una avería en la Sala de máquinas sin decir cuál y escribe tres mensajes en el chat.
2. Otra persona le da al agente los logs de la API y esta petición.

> Estos son los logs de los últimos diez minutos. Dime qué está fallando, qué líneas lo demuestran y qué otra causa has descartado.
> No propongas un arreglo todavía.

3. Se comprueba con el runbook, se apaga la avería y se escribe el [postmortem](../postmortem/plantilla.md).
