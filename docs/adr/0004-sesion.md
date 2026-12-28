# ADR 0004. Cookie firmada, con tienda y mostrador separados

**Estado.** Aceptada para la demo, 2026-12-27. Se sustituye antes de tener clientes reales.

## Contexto

En clase hay que ser Ana y Pepito a la vez, sin registros ni contraseñas. Y aun así la autorización tiene que ser de verdad,
porque es parte del temario.

## Decisión

- Se entra eligiendo una persona. Eso es lo único de mentira.
- La cookie lleva el identificador, la caducidad y una firma. No es legible desde JavaScript ni viaja a otros sitios.
- Tienda y mostrador son dos cookies. Se pueden tener abiertos a la vez en el mismo navegador.
- El rol se lee de la base de datos en cada petición. Copiar la cookie de Ana en la del mostrador no la convierte en Pepito.
- Fuera de local, sin `PEPITO_CLAVE_SESION` no arranca.

## Consecuencias

- Para abrirlo al público se cambia solo la ruta de entrar por un proveedor de identidad. El resto sigue igual.
- Una sesión no se puede cerrar desde el servidor antes de que caduque, a las ocho horas.
