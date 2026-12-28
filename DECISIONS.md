# Decisiones

Lo que alguien preguntaría dentro de tres meses. Una línea si se deshace fácil y un ADR si no.

| Fecha | Decisión | Por qué | Detalle |
|---|---|---|---|
| 2026-12-26 | React, FastAPI, LangGraph y PostgreSQL | Ganan en la matriz y es lo que usa el curso | [ADR 0001](docs/adr/0001-stack.md) |
| 2026-12-26 | Dinero en céntimos y precio del día en cada línea | Cambiarlo después cuesta semanas | [ADR 0002](docs/adr/0002-modelo-de-datos.md) |
| 2026-12-26 | Modo aula por defecto | La clase no puede depender de la red ni de una clave | [ADR 0005](docs/adr/0005-modo-aula.md) |
| 2026-12-26 | El albarán se lee con una expresión regular | Siempre tiene la misma forma. Un modelo cuesta más y acierta menos | `backend/pepito/albaranes.py` |
| 2026-12-26 | La compatibilidad es un dato del catálogo | En frenos no vale «probablemente» | `backend/pepito/catalogo/coches.py` |
| 2026-12-27 | El aviso del mostrador se lee de la tabla | Así no hay dos procesos escribiendo en el mismo hilo | [ADR 0003](docs/adr/0003-avisos-del-mostrador.md) |
| 2026-12-27 | Tienda y mostrador, cookies separadas | Se pueden enseñar los dos a la vez | [ADR 0004](docs/adr/0004-sesion.md) |
| 2026-12-27 | El resultado de una devolución lo redacta el código | Un modelo engañado diría que está hecha | `backend/pepito/agente/grafo.py` |
| 2026-12-27 | La rueda son fotogramas y no 3D en vivo | Se ve igual en un móvil barato y no gasta batería | `blender/rueda.py` |
| 2026-12-28 | Sin librería de animación | Lo que hay se hace con CSS y una función de treinta líneas | `frontend/src/partes/secuencia.ts` |
| 2026-12-28 | Los servidores de despliegue se manejan con Docker Compose | Lo mismo que en local, y se cambia de proveedor sin reescribir nada | [Despliegue](docs/despliegue.md) |
