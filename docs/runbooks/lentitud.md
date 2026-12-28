# Va lento

**Qué nota el cliente.** Mira la pantalla varios segundos antes de la primera palabra.

## Comprobar

1. Sala de máquinas, un mensaje lento. ¿Qué barra es la larga?

| Barra larga | Sospecha |
|---|---|
| Ejecutar | La búsqueda o la base de datos |
| Decidir o Redactar | El modelo |
| Todas | La máquina está sin memoria o sin CPU |

2. `docker stats --no-stream`

## Arreglar

| Causa | Qué hacer |
|---|---|
| Búsqueda | ¿Está encendida la avería simulada? Si no, `EXPLAIN ANALYZE` de la consulta de fragmentos |
| Modelo | Mirar su página de estado. Mientras, un modelo más rápido en `backend/pepito/llm/tarifas.toml` |
| Máquina | Reiniciar la API y mirar si vuelve a crecer |

## Ha terminado cuando

El p95 de los siguientes diez mensajes baja de 6 segundos.
