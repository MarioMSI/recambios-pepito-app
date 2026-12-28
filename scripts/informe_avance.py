"""Informe de avance a partir de los commits y del backlog. El agente lo redacta, los datos salen de aquí.

`uv run --project backend python scripts/informe_avance.py --desde "1 week ago"`
"""

import argparse
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TIPOS = {
    "feat": "Nuevo",
    "fix": "Arreglado",
    "docs": "Documentación",
    "test": "Pruebas",
    "refactor": "Por dentro",
}


def commits(desde: str) -> dict[str, list[str]]:
    orden = ["git", "log", f"--since={desde}", "--no-merges", "--format=%s"]
    r = subprocess.run(orden, cwd=RAIZ, capture_output=True, encoding="utf-8")
    grupos: dict[str, list[str]] = defaultdict(list)
    for linea in r.stdout.splitlines():
        m = re.match(r"(\w+)(?:\([^)]*\))?!?: (.+)", linea)
        grupos[TIPOS.get(m[1], "Otros") if m else "Otros"].append(m[2] if m else linea)
    return grupos


def backlog() -> dict[str, list[str]]:
    estados: dict[str, list[str]] = defaultdict(list)
    for fila in (RAIZ / "docs/backlog.md").read_text("utf-8").splitlines():
        c = [x.strip() for x in fila.strip("|").split("|")]
        if re.fullmatch(r"F\d{2}", c[0]):
            estados[c[-1]].append(f"{c[0]} {c[1]}")
    return estados


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--desde", default="1 week ago")
    desde = p.parse_args().desde
    hechos, estados = commits(desde), backlog()
    total = sum(map(len, estados.values()))
    print(f"# Avance desde {desde}\n\n{len(estados['Hecho'])} de {total} funcionalidades terminadas.")
    for titulo in ("En curso", "Pendiente"):
        if estados[titulo]:
            print(f"\n## {titulo}\n", *(f"- {x}" for x in estados[titulo]), sep="\n")
    for titulo in [*TIPOS.values(), "Otros"]:
        if hechos[titulo]:
            print(f"\n## {titulo}\n", *(f"- {x}" for x in hechos[titulo]), sep="\n")
    if not any(hechos.values()):
        print("\nSin commits en ese periodo.")
    print("\n## Falta que lo escriba una persona\n\n- Qué nos preocupa\n- Qué necesitamos y de quién")
