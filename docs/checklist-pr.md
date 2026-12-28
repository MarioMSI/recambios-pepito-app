# Revisar una PR hecha por un agente

El código de un agente siempre parece bien escrito. Por eso no se revisa la pinta, se revisa si hace lo que tiene que hacer.

## En este orden

1. **¿Hace falta?** Lee la descripción y la tarea. Si hace más de lo que pedía, devuélvela sin mirar el resto.
2. **Los tests primero.** ¿Alguno ha cambiado? ¿Fallarían si el código estuviera mal? ¿Falta el caso feo?
3. **Permisos y datos.** ¿Cada consulta filtra por quien ha entrado? ¿Sale algo que no debería en un error o en un log?
4. **Lo que se ha inventado.** ¿Existen esa función, esa opción y esa dependencia? ¿Ya había algo que hacía lo mismo?
5. **Cuando falla.** ¿Los `except` cierran o dejan pasar? ¿Qué ve el cliente?
6. **Pruébala.** Con la aplicación abierta, no solo leyendo.

## Cómo se comenta

| Mal | Bien |
|---|---|
| «Esto no me convence» | «Con una cookie caducada entra como Ana. Línea 42. Tiene que dar 401» |
| «Habría que testearlo» | «Falta el caso de 14 días exactos, DEV-02» |

Di si bloquea o es una sugerencia. Si no lo entiendes, pregúntalo. Si quien la abrió no lo sabe explicar, no está lista.

## Practicar

[Una PR con errores plantados](ejemplos/pr-con-errores.md), con la solución al final.
