"""Qué generó un agente y quién respondió por ello. Sale del historial de Git y del registro de la aplicación.

`uv run --project backend python scripts/trazabilidad.py`
"""

import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
AGENTES = re.compile(r"^Co-Authored-By: (.*(?:claude|codex|copilot|cursor|gemini|opencode).*?)\s*<", re.I | re.M)
APRUEBA = re.compile(r"^(?:Aprobado-por|Reviewed-by|Signed-off-by): (.+)$", re.M)


def del_codigo() -> list[str]:
    r = subprocess.run(
        ["git", "log", "--no-merges", "--format=%h%x1f%ad%x1f%an%x1f%s%x1f%B%x00", "--date=short"],
        cwd=RAIZ,
        capture_output=True,
        encoding="utf-8",
    )
    filas = []
    for trozo in filter(str.strip, r.stdout.split("\0")):
        h, dia, autor, asunto, cuerpo = trozo.strip().split("\x1f")
        agente, firma = AGENTES.search(cuerpo), APRUEBA.search(cuerpo)
        quien = firma[1] if firma else (f"{autor}, al hacer el commit" if agente else autor)
        filas.append(f"| {h} | {dia} | {asunto} | {agente[1] if agente else 'No'} | {quien} |")
    return filas


def de_la_tienda() -> list[str]:
    from pepito.db import crear_tablas, sesion
    from pepito.modelos import Auditoria
    from sqlalchemy import select

    crear_tablas()
    with sesion() as s:
        return [
            f"| {a.momento:%Y-%m-%d %H:%M} | {a.actor} | {a.accion} | {a.objeto} | {a.aprobado_por or 'No hacía falta'} |"
            for a in s.scalars(select(Auditoria).order_by(Auditoria.id.desc()).limit(50))
        ]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    codigo = del_codigo()
    print("# Trazabilidad\n\n## El código\n")
    print("| Commit | Fecha | Cambio | Agente | Responde |\n|---|---|---|---|---|")
    print(*(codigo or ["| | | Todavía no hay commits | | |"]), sep="\n")
    con = sum("| No |" not in f for f in codigo)
    print(f"\n{con} de {len(codigo)} commits con ayuda de un agente.")
    print("\n## La tienda\n\n| Momento | Quién lo hizo | Acción | Sobre qué | Quién lo aprobó |\n|---|---|---|---|---|")
    print(*(de_la_tienda() or ["| | | Sin actividad | | |"]), sep="\n")
