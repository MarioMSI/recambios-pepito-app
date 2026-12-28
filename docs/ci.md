# Integración continua

La misma vara para todos, lo haya escrito quien lo haya escrito.

## Qué corre en cada PR

| Trabajo | Qué mira | Archivo |
|---|---|---|
| servidor | Formato, tipos, tests con PostgreSQL, documentación y mutaciones | `.github/workflows/ci.yml` |
| web | Tests, tipos y compilación | `.github/workflows/ci.yml` |
| contenedores | Que la aplicación entera arranca y contesta | `.github/workflows/ci.yml` |
| auditoria | Análisis estático, secretos y dependencias | `.github/workflows/seguridad.yml` |
| revisar | El agente comenta | `.github/workflows/agente-revision.yml` |

En local, `scripts/comprobar.py` hace lo mismo en menos de un minuto. Se arregla antes de subir, no a base de empujar.

## Proteger `main`

En GitHub, Settings, Rules, New branch ruleset.

- Exigir pull request con una aprobación y la de quien es dueño del código (`.github/CODEOWNERS`).
- Exigir en verde `servidor`, `web`, `contenedores` y `auditoria`.
- Prohibir el push forzado y no dejar excepciones, tampoco a quien administra.

`revisar` no se exige. Si el agente está caído o se queda sin presupuesto, el equipo tiene que poder seguir.

## El agente dentro del pipeline

| Puede | No puede |
|---|---|
| Comentar una PR | Aprobarla ni fusionarla |
| Proponer un arreglo del CI en una PR en borrador, si alguien lo pide | Cambiar tests, flujos ni dependencias |
| Gastar 1 $ por revisión y 2 $ por arreglo | Seguir cuando se acaba |

Lo que escribe alguien en una PR es un dato y puede traer una orden escondida. Por eso no se lanza con PR de fuera del repositorio, y por eso
tiene los permisos justos.

## Lo que sigue siendo de una persona

Decidir que algo se fusiona, tocar datos o permisos, aceptar una dependencia nueva y pasar a producción.

## Practicar

Rompe algo en una rama. Cambia el 14 por un 15 en las reglas, abre la PR y mira qué trabajo protesta, con qué mensaje y cuánto tarda.
