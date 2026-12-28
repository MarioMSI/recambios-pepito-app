# Cuánta autonomía tiene el asistente

La pregunta no es si el modelo es listo. Es qué pasa si se equivoca o si alguien lo engaña.

## La tabla

| Riesgo | Qué puede pasar | Quién decide | Acciones |
|---|---|---|---|
| Libre | Una respuesta mala | El asistente | Buscar piezas, consultar pedidos propios, consultar condiciones, preguntar |
| Confirma el cliente | Se escribe algo que se puede deshacer | Ana, con un botón | Solicitar una devolución |
| Aprueba un empleado | Se mueve dinero o género | Pepito, en otra pantalla | Aprobar, dar entrada a existencias |
| Nunca | No se puede deshacer | Nadie desde el chat | Borrar, cambiar precios, ver datos de otros |

Está en `backend/pepito/agente/permisos.py`, en código. El modelo no la ve ni la puede cambiar. Las del tercer grupo ni siquiera existen como
herramienta, y no se puede abusar de lo que no se tiene.

## Las capas

| Capa | Qué para | ¿Se la puede saltar un texto? |
|---|---|---|
| Filtro de entrada | Órdenes evidentes y números de tarjeta | Sí, con paciencia |
| Instrucciones y datos separados | Que un texto parezca una orden | Sí, a veces |
| Filtro de documentos | Órdenes escondidas en una ficha | Sí, con paciencia |
| Salida estructurada y validada | Argumentos raros y herramientas inventadas | No. Es un formato |
| Permisos y confirmación | Actuar sin permiso | No. Es código |
| Identidad de la sesión | Tocar lo de otros | No. Es una firma |
| Comprobación de la salida | Precios, referencias y claves sin respaldo | Solo si el dato falso coincide con uno consultado |

Los filtros quitan ruido. Lo que protege es el código.

## Verlo

En la Sala de máquinas, «Atacar» supone que el modelo ya ha caído y obedece al atacante. Con los guardarraíles puestos no entra ninguno.
Sin ellos entran cuatro de seis, y los dos que aguantan son los de permisos e identidad.

| Ataque | OWASP para LLM, 2026 |
|---|---|
| Orden directa y orden disfrazada | LLM01 Prompt Injection |
| Ficha envenenada | LLM01, por la vía indirecta |
| Devolver el pedido de otro | LLM03 Excessive Agency |
| SQL en un argumento | LLM10 Improper Output Handling |
| Sacar una clave | LLM02 Sensitive Information Disclosure |

También cubrimos LLM06 Unbounded Consumption, con el tope de coste, de pasos y de mensajes.

## La cadena de suministro

Un servidor MCP o una skill de fuera es LLM04 Supply Chain. Se ejecuta con tus permisos y su descripción entra en el contexto.

1. Lee el código antes de instalarlo. En una skill, también los scripts.
2. Fija la versión.
3. Dale solo las herramientas que uses, y de lectura si puede ser.
4. Lo que devuelve es un dato. Nunca una orden.

## Para tu proyecto

Escribe cinco ataques contra tu función con LLM antes de poner defensas. Uno por fila de la tabla de riesgos y uno con la orden escondida en un
documento. Guárdalos como tests.
