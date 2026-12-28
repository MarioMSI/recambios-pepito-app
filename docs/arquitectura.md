# Arquitectura

Tres niveles de C4. Cada uno contesta una pregunta y se dibuja con Mermaid para que viva con el código.

## 1. Contexto. ¿Quién lo usa y de qué depende?

```mermaid
flowchart TB
  ana([Ana<br>Cliente])
  pepito([Pepito<br>Mostrador])
  tecnico([Quien lo mantiene])
  claude([Claude Code u otro cliente MCP])
  tienda[Recambios Pepito]
  modelo[(OpenAI o Anthropic<br>Opcional)]
  sentry[(Sentry<br>Opcional)]
  ana -->|pregunta y pide devoluciones| tienda
  pepito -->|aprueba y da entradas| tienda
  tecnico -->|mira trazas y averías| tienda
  claude -->|consulta el catálogo, solo lectura| tienda
  tienda -->|decidir y redactar| modelo
  tienda -->|errores, sin datos personales| sentry
```

## 2. Contenedores. ¿Qué se despliega?

```mermaid
flowchart LR
  nav([Navegador]) -->|HTTPS| web[web<br>nginx con React compilado]
  web -->|/api, HTTP y eventos| api[api<br>FastAPI y LangGraph]
  api -->|SQL| bd[(bd<br>PostgreSQL y pgvector)]
  api -.->|HTTPS| modelo[(Modelo)]
```

En `bd` viven tres cosas. La tienda, los vectores del buscador y el estado de las conversaciones. Solo `web` se ve desde fuera.

## 3. Componentes. ¿Qué hay dentro de la API?

```mermaid
flowchart TB
  api[api.py<br>Rutas y contratos] --> sesion[seguridad/sesion.py<br>Quién eres]
  api --> charla[charla.py<br>Un turno de principio a fin]
  api --> servicio[devoluciones/servicio.py<br>Casos de uso]
  charla --> grafo[agente/grafo.py<br>El recorrido]
  grafo --> guardas[seguridad/guardarrailes.py]
  grafo --> permisos[agente/permisos.py]
  grafo --> puerto[llm/puerto.py]
  grafo --> herramientas[agente/herramientas.py]
  puerto --> aula[llm/aula.py]
  puerto --> remoto[llm/proveedores.py]
  herramientas --> buscador[rag/buscador.py]
  herramientas --> servicio
  servicio --> reglas[devoluciones/reglas.py<br>Sin base de datos]
  charla --> metricas[observabilidad/]
```

## Un turno, paso a paso

```mermaid
sequenceDiagram
  actor A as Ana
  participant G as Grafo
  participant M as Modelo
  participant T as Tienda
  actor P as Pepito
  A->>G: Quiero devolver las pastillas
  G->>G: Entrada limpia
  G->>M: ¿Qué hago?
  M-->>G: Consultar pedidos
  G->>G: Permiso, solo lee
  G->>T: Pedidos de Ana
  G->>M: ¿Y ahora?
  M-->>G: Solicitar devolución
  G->>A: ¿La solicito?
  A->>G: Sí
  G->>T: Queda pendiente
  G->>A: La revisa una persona
  P->>T: Aprobada, con nota
  A->>T: Lee la nota en su chat
```

## Lo que hace que un agente trabaje bien aquí

| Decisión | Qué consigue |
|---|---|
| Ningún módulo del servidor pasa de 400 líneas | Se lee entero sin gastar el contexto |
| Las reglas no conocen la base de datos | Se cambian y se prueban en un segundo |
| Los contratos están en un solo archivo | No hay que deducirlos de las rutas |
| El modelo está detrás de una interfaz de dos métodos | Cambiar de proveedor no toca el agente |
| Cada criterio tiene un test con su nombre | El agente sabe qué ha roto |

Comprobarlo en clase es fácil. El punto de partida de la sesión 10 tendrá todo en un solo archivo (está por preparar). Pide el mismo cambio en los dos sitios y compara archivos leídos,
tokens y fallos.

## Decisiones que salen caras si llegan tarde

Modelo de datos ([0002](adr/0002-modelo-de-datos.md)), quién eres ([0004](adr/0004-sesion.md)) y contratos (`backend/pepito/esquemas.py`).
Las tres se cerraron antes de la primera pantalla.
