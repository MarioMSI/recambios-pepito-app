# OpenSpec, Spec Kit y Kiro

Las tres ordenan lo mismo que hacemos aquí a mano. Versiones vistas el 2026-12-28. Compruébalas antes de la clase.

| | A mano, como aquí | OpenSpec | Spec Kit | Kiro |
|---|---|---|---|---|
| Qué es | Carpeta `docs/specs/` y un comando | Herramienta de terminal | Herramienta de terminal, de GitHub | Entorno completo, con editor y terminal |
| Versión | | 2.4.2 | 1.5.1 | Se actualiza sola |
| Se instala con | Nada | `npm install -g @fission-ai/openspec@latest` | `uv tool install specify-cli` | Instalador propio |
| Funciona con tu agente | Sí | Sí, con varios | Sí, con varios | Trae el suyo |
| Va mejor en | Proyectos pequeños y para entender la idea | Código que ya existe y cambia poco a poco | Proyectos nuevos, con plan por fases | Equipos que quieren todo en un sitio |
| Lo que cuesta | La disciplina la pones tú | Aprender su forma de proponer cambios | Genera muchos archivos que alguien tiene que leer | Te ata a su editor |

## Cuándo no compensan

- Una persona y un proyecto de semanas. Con una carpeta y un comando basta.
- El equipo todavía no escribe specs. Primero el hábito y después la herramienta.
- Si nadie lee lo que genera. Un plan de diez páginas que no se lee es peor que uno de diez líneas.

## Prueba corta

En una copia del repositorio, instala una y pide el cambio 001 con ella. Compara con
[cómo lo hicimos a mano](cambios/001-pieza-electrica.md). Qué archivos ha creado, cuáles has leído y qué ha preguntado que nosotros no.
