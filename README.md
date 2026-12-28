# Recambios Pepito

> **Diseñada y desarrollada de principio a fin por José Manuel Cañadas Berga.**
> AI Engineer, desarrollador full stack y creador de contenido, [@josemacanbe](https://www.youtube.com/@josemacanbe).

Tienda de recambios con un asistente que entiende síntomas, comprueba si la pieza le vale a tu coche y prepara
devoluciones que aprueba una persona. Se usa como proyecto en el Intensive Master Desarrollo Agéntico.

Está terminado. En cada sesión se le quita una parte y se vuelve a construir en directo.
La tienda, los precios y las personas son inventados.

## Arrancar

Necesitas [uv](https://docs.astral.sh/uv/), Node 24 y pnpm. Con esto funciona sin Docker, sin claves y sin red.

```bash
cd backend && uv sync && uv run uvicorn pepito.api:app --port 8000
```

```bash
cd frontend && pnpm install && pnpm dev
```

Abre <http://localhost:5173>. Con Docker, `docker compose up --build` levanta PostgreSQL, la API y la web en <http://localhost:8080>.

Para usar un modelo de verdad, copia `.env.example` a `.env`, pon tu clave y cambia `PEPITO_PROVEEDOR`.

## Qué hay dentro

| Parte | Para quién | Dónde |
|---|---|---|
| Tienda y asistente | Quien tiene un coche y un problema | `/`, `/tienda`, `/pregunta` |
| Mostrador | Pepito, que aprueba devoluciones y da entrada a género | `/mostrador` |
| Sala de máquinas | Quien mantiene esto. Trazas, coste, ataques y averías | `/maquinas` |

React en el navegador, FastAPI y LangGraph en el servidor, PostgreSQL con pgvector detrás. SQLite si no hay Docker.

## Por dónde seguir

- Vas a tocar código, tú o tu agente → [AGENTS.md](AGENTS.md) y [mapa del código](docs/mapa-del-codigo.md)
- Quieres saber por qué está hecho así → [DECISIONS.md](DECISIONS.md) y [arquitectura](docs/arquitectura.md)
- Eres alumno o profesor → [qué parte enseña cada sesión](docs/cobertura.md)
- Lo recibes para continuarlo → [entrega](docs/entrega.md)

## Comprobar que todo va bien

```bash
uv run --project backend python scripts/comprobar.py
```

Pasa formato, tipos, tests, documentación y la compilación de la web. Es lo mismo que corre en cada PR.

## Quién la ha hecho

**José Manuel Cañadas Berga** es el autor único de Recambios Pepito. Todo lo que hay en este repositorio es trabajo suyo.

| Parte | Qué ha hecho |
|---|---|
| Producto | La tienda, el mostrador y la Sala de máquinas, y cómo encajan para enseñar un agente por dentro |
| Diseño | La identidad, cada pantalla en móvil y en escritorio, y la portada que se desmonta al bajar |
| 3D | La rueda y las piezas del catálogo, modeladas y renderizadas en Blender |
| Agente | El recorrido en LangGraph, la búsqueda, los permisos y la aprobación humana |
| Servidor y web | La API en Python, la aplicación en React y la base de datos |
| Calidad y seguridad | Los tests, la batería de ataques, el laboratorio de seguridad y la integración continua |
| Documentación | Las specs, las decisiones, los runbooks y la cobertura de las 20 sesiones |

José Manuel ha liderado un equipo de más de 14 desarrolladores en un ERP SaaS, da clase de inteligencia artificial y desarrollo, y divulga
sobre IA y programación en español en YouTube, donde tiene la placa de plata. Más sobre su trabajo en
[josemacanbe.com](https://www.josemacanbe.com).

Los derechos de explotación están cedidos a Powereducation, S.L. (thePower). La autoría y las condiciones de uso están en
[AUTORIA.md](AUTORIA.md).
