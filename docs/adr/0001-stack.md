# ADR 0001. React, FastAPI, LangGraph y PostgreSQL

**Estado.** Aceptada, 2026-12-26.

## Contexto

Un proyecto para enseñar, que en diez semanas pasa por veinte sesiones y dos profesores. Tiene que arrancar en el portátil de
cualquiera, incluir un agente de verdad y poder desplegarse.

## Opciones

De 1 a 5. El peso lo pone el equipo, el agente propone notas y se discuten. Estas son un punto de partida para hacerlo en clase.

| Criterio | Peso | React y FastAPI | Next.js entero | Django con plantillas |
|---|---|---|---|---|
| Cuánto sabe el modelo de esta tecnología | 25 % | 5 | 4 | 5 |
| Ecosistema de agentes | 25 % | 5 | 3 | 4 |
| Lo que ya sabe el equipo | 20 % | 5 | 4 | 3 |
| Arrancar en un portátil | 15 % | 4 | 5 | 4 |
| Respuesta palabra a palabra | 15 % | 5 | 5 | 3 |
| **Total** | | **4,85** | **4,05** | **3,90** |

## Decisión

- **Servidor.** Python 3.12, FastAPI y SQLAlchemy.
- **Agente.** LangGraph. Da estado guardado, pausas para preguntar y recorrido visible, que es lo que se enseña.
- **Datos.** PostgreSQL con pgvector. Una sola base de datos para la tienda y para la búsqueda. SQLite sin Docker.
- **Web.** React con Vite. Sin framework de servidor, porque no hay nada que indexar.
- **Modelos.** OpenAI y Anthropic, intercambiables detrás de `backend/pepito/llm/puerto.py`.

## Consecuencias

- Dos lenguajes y dos instalaciones. Se paga con un README corto y con Docker.
- LangGraph pesa más que un bucle a mano. A cambio, la pausa y la reanudación vienen hechas.
- Hay que probar en las dos bases de datos. El CI lo hace.
