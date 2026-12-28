# Cobertura del temario

Cada punto del temario oficial tiene aquí una pieza concreta del repositorio.
Si una pieza no existe, la sesión no está cubierta.

- ✅ Existe. Si es código, se ha ejecutado.
- 🟡 Está escrita, pero falta algo para verla entera donde le toca. El CI ya pasa en GitHub y queda proteger la rama. La revisión
  del agente, el release y el despliegue no se han ejecutado, porque necesitan una clave, una etiqueta y un servidor.

La aplicación se termina primero y las clases la desmontan. Por eso la columna **Punto de partida** dice qué se quita
del proyecto final para poder construirlo en directo. Cada punto de partida será una etiqueta de Git, `sNN-inicio`.
**Las etiquetas todavía no existen.** Se crean al preparar cada sesión, cuando la estructura de carpetas esté cerrada.

## Bloque 1. Preparar al agente y el problema

| Sesión | Punto del temario | Pieza en Pepito | Punto de partida | Estado |
|---|---|---|---|---|
| S1 Harness | System prompt, contexto, permisos, tools, MCP, skills, hooks y subagentes | `AGENTS.md`, `.claude/settings.json`, `docs/harness.md` con el mapa de piezas | Repositorio vacío con el `README` | ✅ |
| S1 | CLI frente a IDE agéntico | `docs/harness.md`, comparativa | | ✅ |
| S1 | Permisos, sandbox y secretos fuera | `.claude/settings.json`, `.gitignore`, `.env.example` | | ✅ |
| S2 Problema | Brief de una página, usuarios, restricciones, criterio de éxito | `docs/brief.md` | Sin `docs/brief.md` | ✅ |
| S2 | El agente como consultor, modo plan, meta-prompting | `.claude/commands/entrevista.md` y `docs/ejemplos/brief-vago.md` | | ✅ |
| S3 Plan | Funcionalidades con criterios de aceptación y prioridad | `docs/backlog.md` | Brief sin backlog | ✅ |
| S3 | Cinco fases de la sesión, handoff y contexto degradado | `docs/sesion-de-trabajo.md`, `docs/handoff/plantilla.md`, `.claude/commands/handoff.md` | | ✅ |
| S4 Costes | Elección de stack con criterios | `docs/adr/0001-stack.md` con matriz ponderada | Sin ADR ni presupuesto | ✅ |
| S4 | Precio por millón, entrada y salida, caché, suscripción o API, coste por sesión y por función | `docs/costes.md`, `backend/pepito/llm/tarifas.toml` y panel de coste en Sala de máquinas | | ✅ |
| S4 | Modelo según la tarea | `backend/pepito/llm/router.py` | | ✅ |
| S4 | Presupuesto con infraestructura y terceros | `docs/costes.md` | | ✅ |
| S5 Skills y hooks | Slash command, skill con script y cuándo pasar de uno a otra | `docs/ejemplos/cuatro-formas.md`, `.claude/commands/ficha.md` y `.claude/skills/alta-pieza/` | Sin `commands`, `skills` ni `hooks` | ✅ |
| S5 | Hooks para formatear y probar, bloquear comandos y avisar | `.claude/hooks/` | | ✅ |

## Bloque 2. Extender, documentar y especificar

| Sesión | Punto del temario | Pieza en Pepito | Punto de partida | Estado |
|---|---|---|---|---|
| S6 MCP y multiagente | Instalar un MCP y construir uno mínimo | `backend/pepito/mcp_server.py` y `.mcp.json` | Sin servidor MCP ni subagentes | ✅ |
| S6 | MCP frente a skill más CLI en tokens | `backend/pepito/cli.py` y `scripts/comparar_mcp_cli.py` | | ✅ |
| S6 | Subagentes, worktrees y handoff entre agentes | `.claude/agents/revisor.md`, `.claude/agents/explorador.md`, `docs/multiagente.md` | | ✅ |
| S7 Documentar | README, AGENTS, DECISIONS, comentarios, docstrings, commits y PR | `README.md`, `DECISIONS.md`, `CONTRIBUTING.md`, `.github/pull_request_template.md` | Código sin documentación | ✅ |
| S7 | Documentación sincronizada con el código | `scripts/comprobar_docs.py`, usado por un hook y por el CI | | ✅ |
| S8 Spec | Casos de uso, contratos de datos y API, criterios y fuera de alcance | `docs/specs/devoluciones.md` | Sin la función de devoluciones | ✅ |
| S8 | Spec escrita con preguntas del agente y cuándo sobra | `.claude/commands/spec.md`, `docs/specs/README.md` | | ✅ |
| S9 Implementar | Tarea a tarea desde la spec | `docs/specs/devoluciones-tareas.md`, `backend/pepito/devoluciones/` | Spec aprobada, sin código | ✅ |
| S9 | Cambio de requisito, spec y código coherentes | `docs/specs/cambios/001-pieza-electrica.md` | | ✅ |
| S9 | OpenSpec, Spec Kit y Kiro | `docs/specs/frameworks.md` | | ✅ |
| S10 Arquitectura | Modelo de datos, contratos y autenticación a tiempo | `backend/pepito/modelos.py`, `backend/pepito/esquemas.py`, `backend/pepito/seguridad/sesion.py` | Todo en un `app.py` desordenado | ✅ |
| S10 | Módulos pequeños, interfaces explícitas y tests como especificación | Estructura de `backend/pepito/` | | ✅ |
| S10 | ADR y C4 en Mermaid | `docs/adr/`, `docs/arquitectura.md` | | ✅ |

## Bloque 3. Construir bien y en equipo

| Sesión | Punto del temario | Pieza en Pepito | Punto de partida | Estado |
|---|---|---|---|---|
| S11 Construir | Función de principio a fin dirigiendo al agente | Devolución con aprobación humana, de la base de datos a la pantalla | API hecha, sin pantalla | ✅ |
| S11 | Entrar en código existente | `docs/mapa-del-codigo.md` | | ✅ |
| S11 | Reproducir, hipótesis, logs y git bisect | `scripts/sembrar_fallo.py` y `scripts/bisect.sh` | Historial con un fallo sembrado | ✅ |
| S11 | Lo que no se delega | `AGENTS.md`, apartado propio | | ✅ |
| S12 Testing | Tests derivados de la spec | `backend/tests/test_devoluciones.py`, con el código del criterio en cada test | Función sin tests | ✅ |
| S12 | TDD agéntico y trampas del agente | `docs/testing.md`, `scripts/mutar.py` | | ✅ |
| S12 | Tests sobre código existente, qué probar y qué no | `docs/testing.md` | | ✅ |
| S12 | Mocks y snapshots para llamadas a LLM | `backend/tests/test_agente.py` y `backend/tests/snapshots/` | | ✅ |
| S13 Equipo | Contexto compartido, convenciones y reparto | `AGENTS.md`, `CONTRIBUTING.md`, `.github/CODEOWNERS` | | ✅ |
| S13 | Revisar una PR hecha por un agente | `docs/ejemplos/pr-con-errores.md`, `docs/checklist-pr.md` | PR con errores plantados | ✅ |
| S13 | Informe de avance y explicación a perfiles no técnicos | `scripts/informe_avance.py`, `docs/ejemplos/nota-direccion.md` | | ✅ |
| S14 CI | Rama protegida, tests, linter y typecheck | `.github/workflows/ci.yml`, `docs/ci.md` | Sin `.github/workflows` | 🟡 |
| S14 | El agente en el pipeline y qué supervisa una persona | `.github/workflows/agente-revision.yml` | | 🟡 |
| S15 Versionado | SemVer, commits convencionales, changelog y notas | `CHANGELOG.md`, `scripts/version.py`, `.github/workflows/release.yml` | Sin versiones | 🟡 |
| S15 | Staging y producción, feature flags y rollback | `backend/pepito/flags.py`, `docs/release.md` | | ✅ |
| S15 | Contar la release al equipo y a negocio | `docs/ejemplos/comunicado-release.md` | | ✅ |

## Bloque 4. Producción, seguridad y cierre

| Sesión | Punto del temario | Pieza en Pepito | Punto de partida | Estado |
|---|---|---|---|---|
| S16 Despliegue | Dockerfile y compose | `backend/Dockerfile`, `frontend/Dockerfile`, `compose.yaml` | Sin contenedores | ✅ |
| S16 | PaaS, nube o serverless con coste real | `docs/despliegue.md` | | ✅ |
| S16 | Secretos por entorno y pipeline de despliegue | `.github/workflows/deploy.yml`, `compose.prod.yaml` | | 🟡 |
| S17 Seguridad del código | Inyección, secretos, validación y autorización, con OWASP Top 10 | `seguridad/laboratorio/` con los fallos sembrados, aislado de la app | Laboratorio sin corregir | ✅ |
| S17 | Auditoría con el agente y puerta en CI | `.claude/skills/auditoria/`, `.github/workflows/seguridad.yml` | | ✅ |
| S18 Seguridad del LLM | Prompt injection directa e indirecta | `backend/pepito/seguridad/ataques.py` y botón de ataque en Sala de máquinas | Guardarraíles apagados con flag | ✅ |
| S18 | Agencia excesiva, fuga de datos y salida insegura | `backend/pepito/seguridad/guardarrailes.py` | | ✅ |
| S18 | Validar tool calls, salida estructurada, filtrado y autonomía según riesgo | `backend/pepito/agente/permisos.py`, `docs/autonomia.md` | | ✅ |
| S19 Observabilidad | Logs estructurados, trazas, métricas y Sentry | `backend/pepito/observabilidad/` | Solo `print` | ✅ |
| S19 | Incidente simulado que diagnostica el agente | `backend/pepito/observabilidad/averias.py` y botón de avería | | ✅ |
| S19 | Cadena de llamadas, coste por petición y latencia | Sala de máquinas | | ✅ |
| S19 | Alertas y runbooks | `docs/runbooks/`, `backend/pepito/observabilidad/alertas.py` | | ✅ |
| S20 Cierre | Qué generó el agente y quién lo aprobó | `docs/trazabilidad.md`, `scripts/trazabilidad.py` | Sin gobernanza | ✅ |
| S20 | EU AI Act, ISO/IEC 42001 y NIST AI RMF | `docs/gobernanza/` | | ✅ |
| S20 | Postmortem, diez pasos y entrega a otra persona | `docs/postmortem/`, `docs/diez-pasos.md`, `docs/entrega.md` | | ✅ |

## Los nueve entregables del TFM

Pepito hace de TFM de ejemplo, así que el alumnado ve los nueve terminados.

| Entregable | Dónde está |
|---|---|
| 1. Problema y plan | `docs/brief.md`, `docs/backlog.md` |
| 2. Tecnología y costes, estimado frente a real | `docs/adr/0001-stack.md`, `docs/costes.md` |
| 3. Kit agéntico | `AGENTS.md`, `.claude/`, `.mcp.json` |
| 4. Spec y arquitectura | `docs/specs/`, `docs/arquitectura.md`, `docs/adr/` |
| 5. Calidad y seguridad | `backend/tests/`, `.github/workflows/`, `docs/autonomia.md` |
| 6. Informe antes y después | `docs/antes-y-despues.md` |
| 7. Documentación | `README.md`, `DECISIONS.md`, `CHANGELOG.md`, `docs/trazabilidad.md` |
| 8. Producción | `docs/despliegue.md`, `docs/runbooks/` |
| 9. Comunicación | `docs/demo-10-minutos.md`, `docs/una-pagina.md` |

## Comprobación

`scripts/comprobar_docs.py` lee estas tablas y falla si una fila no tiene estado o cita un archivo que no existe. Corre en cada PR.
