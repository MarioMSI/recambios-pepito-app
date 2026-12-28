# Mapa del código

Por dónde entrar sin leerlo todo. `scripts/comprobar_docs.py` falla si falta un módulo del servidor.

## Si quieres cambiar…

| Quiero | Empieza por | Después mira |
|---|---|---|
| Una regla de devolución | `docs/specs/devoluciones.md` | `backend/pepito/devoluciones/reglas.py` |
| Lo que el agente puede hacer | `backend/pepito/agente/permisos.py` | `backend/pepito/agente/herramientas.py` |
| Lo que encuentra el buscador | `backend/tests/test_rag.py` | `backend/pepito/rag/buscador.py` |
| El tono de las respuestas | `backend/pepito/llm/proveedores.py` | `backend/tests/snapshots/` |
| El modelo o su precio | `backend/pepito/llm/tarifas.toml` | `backend/pepito/llm/router.py` |
| Un dato de una pieza | `backend/pepito/catalogo/fichas.json` | La skill `alta-pieza` |
| La portada | `frontend/src/paginas/portada.tsx` | `blender/rueda.py` |

## Servidor, en `backend/pepito/`

| Módulo | Qué hace |
|---|---|
| `api.py` | Rutas. Valida, comprueba quién llama y delega |
| `esquemas.py` | Contratos de entrada y salida |
| `config.py` | Variables de entorno. Ningún secreto con valor por defecto |
| `db.py` | Conexión y transacciones |
| `modelos.py` | Tablas |
| `semilla.py` | Datos de la demo, con fechas relativas a hoy |
| `charla.py` | Un turno de principio a fin. Lanza el grafo, emite eventos y guarda la traza |
| `agente/grafo.py` | El recorrido, con sus seis nodos |
| `agente/herramientas.py` | Lo que el agente puede consultar o pedir |
| `agente/permisos.py` | Riesgo de cada acción y validación de argumentos |
| `llm/puerto.py` | Contrato de un modelo |
| `llm/proveedores.py` | OpenAI y Anthropic |
| `llm/aula.py` | Cerebro de reglas, sin red |
| `llm/router.py` | Qué modelo hace cada tarea y cuánto cuesta |
| `rag/buscador.py` | Búsqueda mixta. Descarta con motivo |
| `rag/vectores.py` | Vectores locales o de OpenAI |
| `catalogo/coches.py` | Entiende el coche y dice si una pieza le vale |
| `devoluciones/reglas.py` | Reglas puras, con el código de cada criterio |
| `devoluciones/servicio.py` | Solicitar y resolver |
| `albaranes.py` | Lee un albarán sin modelo |
| `foto.py` | Reconoce una pieza en una foto |
| `flags.py` | Interruptores sin desplegar |
| `seguridad/sesion.py` | Cookie firmada, roles y límite de mensajes |
| `seguridad/guardarrailes.py` | Filtros de entrada, documentos y salida |
| `seguridad/ataques.py` | Seis ataques contra un modelo que ya ha caído |
| `observabilidad/registro.py` | Logs en JSON y Sentry |
| `observabilidad/metricas.py` | Percentiles, coste y respaldo |
| `observabilidad/alertas.py` | Cuándo avisar y qué runbook abrir |
| `observabilidad/averias.py` | Fallos simulados |
| `consultas.py` | Lo que comparten el MCP y la terminal |
| `mcp_server.py` | Servidor MCP de solo lectura |
| `cli.py` | Las mismas consultas desde la terminal |

## Web, en `frontend/src/`

| Archivo | Qué hace |
|---|---|
| `main.tsx` | Rutas |
| `marco.tsx` | Cabecera, menú y pie |
| `api.ts` | Tipos, peticiones y lectura de eventos |
| `sesion.tsx` | Quién eres y qué coche tienes |
| `charla.ts` | Estado de la conversación |
| `datos.ts` | Pedir datos y refrescarlos |
| `estilos.css` | Colores, tipografía y utilidades |
| `paginas/` | Una por pantalla |
| `partes/secuencia.ts` | Los fotogramas atados al scroll |
| `partes/circuito.tsx` | El dibujo del agente y la traza |

## Preguntas para entrar en código ajeno

1. ¿Por dónde entra una petición y dónde se guarda el resultado?
2. ¿Qué archivo cambia más? `git log --format= --name-only | sort | uniq -c | sort -rn | head`
3. ¿Qué se rompería si borro esto? Bórralo en una rama y mira qué test protesta.
