# ADR 0003. El aviso del mostrador se lee, no se escribe en la conversación

**Estado.** Aceptada, 2026-12-27.

## Contexto

Ana pide una devolución por el chat y Pepito la aprueba una hora después. Ella tiene que enterarse en el mismo chat.

## Opciones

1. **El grafo se queda parado hasta que conteste el mostrador.** Es lo que sale solo con LangGraph. Pero Ana no puede
   preguntar nada más mientras tanto, y una hora parado es mucho.
2. **El mostrador escribe en la conversación.** Entonces dos procesos pueden escribir en el mismo hilo a la vez, y uno pisa al otro.
3. **El aviso se saca de la tabla de devoluciones al leer el chat.** Hay un solo dato y un solo sitio donde se escribe.

## Decisión

La 3. El grafo solo se para para lo que Ana puede contestar en ese momento, que es confirmar. Lo que tiene que contestar
Pepito es un dato de la tienda, y `backend/pepito/charla.py` lo mezcla con los mensajes por fecha.

## Consecuencias

- Ana puede seguir hablando mientras espera.
- El modelo no ve la respuesta del mostrador en su historial. Si pregunta por ella, la busca en sus pedidos.
- La web pregunta cada tres segundos mientras hay algo pendiente. Con mucha gente a la vez convendría que avisara el servidor.
