# Ficha del sistema

| | |
|---|---|
| Nombre | Asistente de Recambios Pepito |
| Para qué | Encontrar la pieza de un síntoma, consultar pedidos y preparar devoluciones |
| Quién lo usa | Clientes de la tienda. El mostrador revisa |
| Nivel según el reglamento europeo | Transparencia |
| Modelos | Los de `backend/pepito/llm/tarifas.toml`, o ninguno en modo aula |
| Datos personales | Nombre, coche y pedidos. En la demo son inventados |
| Qué sale hacia el proveedor del modelo | Mensaje, nombre, coche y lo consultado para contestar. Las tarjetas se tapan antes |
| Cuánto se guarda | Sin límite en la demo. En producción hay que decidirlo |
| Decide solo | Qué buscar y cómo contarlo |
| No decide | Si una pieza vale para un coche, cuánto cuesta y si se devuelve el dinero |
| Supervisión | Confirma el cliente y aprueba un empleado |
| Fallos conocidos | Con descripciones vagas propone varias piezas. En modo aula no entiende lo que no tiene previsto |
| Cómo se apaga | Interruptor `devoluciones` o `PEPITO_PROVEEDOR=aula` |
| Responsable | Quien firme la entrega |

## Pendiente antes de tener clientes

- [ ] Decidir cuánto tiempo se guardan las conversaciones y borrarlas solas
- [ ] Aviso de privacidad y contrato de tratamiento de datos con el proveedor del modelo
- [ ] Una forma de pedir que te borren
