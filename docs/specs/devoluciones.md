# Spec. Devoluciones con aprobación humana

**Estado.** Aprobada, versión 2 (incluye el [cambio 001](cambios/001-pieza-electrica.md)).
**Código.** `backend/pepito/devoluciones/` · **Tests.** `backend/tests/test_devoluciones.py`

## Objetivo

Que un cliente pida una devolución hablando y que Pepito la resuelva en un minuto, sin que el asistente pueda devolver dinero.

## Casos de uso

1. Ana dice que quiere devolver unas pastillas. El asistente encuentra el pedido, pregunta lo que falta y le enseña lo que va a pedir.
2. Ana confirma. La solicitud queda pendiente.
3. Pepito la ve en el mostrador con lo que tiene que mirar, y la aprueba o la rechaza con una nota.
4. Ana lee la respuesta en el mismo chat.

## Reglas y criterios

| Código | Criterio | Si no se cumple |
|---|---|---|
| DEV-01 | El pedido tiene que constar como entregado | No se admite y se dice |
| DEV-02 | No han pasado más de 14 días exactos desde la entrega | No se admite y se dice |
| DEV-03 | La pieza no se ha montado | No se admite. Si es eléctrica, con su propio motivo |
| DEV-04 | Conserva el embalaje original | No se admite, salvo DEV-07 |
| DEV-05 | Solicitar no devuelve dinero ni existencias. Solo resuelve un empleado | Error de permiso |
| DEV-06 | Pedir dos veces la misma línea devuelve la misma solicitud | No se crea otra |
| DEV-07 | Una eléctrica sin montar y sin caja se admite con aviso de probarla | No aplica |
| DEV-08 | Un pedido ajeno y uno que no existe dan la misma respuesta | No se da ninguna pista |
| DEV-09 | Al aprobar vuelven las existencias y queda quién la aprobó | No se aprueba |
| DEV-10 | Una devolución se resuelve una sola vez | Se dice cómo estaba y no cambia nada |

## Datos

`Devolucion` guarda línea, motivo, si está montada, si tiene caja, estado, aviso, nota y quién la resolvió.
Los estados son `pendiente`, `aprobada` y `rechazada`. No hay vuelta atrás desde los dos últimos.

## Contrato

La identidad siempre sale de la cookie. Si alguien manda un usuario en el cuerpo, se ignora.

| Ruta | Quién | Entra | Sale |
|---|---|---|---|
| `POST /api/charla` | Cliente | `{mensaje}` | Eventos. `confirmar` trae pedido, pieza, importe y condiciones |
| `POST /api/charla/confirmar` | Cliente | `{si}` | Eventos. `409` si no hay nada pendiente |
| `GET /api/mostrador/devoluciones` | Empleado | | Lista, con las pendientes primero |
| `POST /api/mostrador/devoluciones/{id}` | Empleado | `{aprobar, nota}` | La devolución. `404` si no existe y `409` si ya estaba resuelta |

## Fuera de alcance

Reembolso del dinero, recogida a domicilio, devolver solo parte de las unidades, cambiar una pieza por otra y fotos del estado.

## Preguntas abiertas

- Si Pepito no contesta en 48 horas, ¿se avisa a alguien? Hoy no pasa nada.
- ¿Quién puede reabrir una rechazada por error? Hoy, nadie desde la pantalla.
