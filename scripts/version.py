"""Calcula la siguiente versión y las notas a partir de los commits convencionales.

`uv run --project backend python scripts/version.py` enseña lo que haría. Con `--aplicar` escribe el
CHANGELOG y cambia el número donde aparece. Crear la etiqueta y publicarla lo hace una persona.
"""

import argparse
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SECCIONES = {"feat": "Añadido", "fix": "Arreglado", "perf": "Más rápido", "security": "Seguridad"}
DONDE = [
    (RAIZ / "backend/pyproject.toml", r'(?m)^version = "[^"]+"', 'version = "{}"'),
    (RAIZ / "backend/pepito/api.py", r'version="[^"]+"', 'version="{}"'),
    (RAIZ / "frontend/package.json", r'"version": "[^"]+"', '"version": "{}"'),
]
COMMIT = re.compile(r"(?P<tipo>\w+)(?:\([^)]*\))?(?P<rompe>!)?: (?P<que>.+)")


def git(*args: str) -> str:
    r = subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, encoding="utf-8")
    return r.stdout.strip() if r.returncode == 0 else ""


def siguiente(actual: str, mensajes: list[str]) -> str | None:
    """SemVer. Romper sube la mayor, añadir la menor y arreglar el parche. Con 0.x, romper sube la menor."""
    a, b, c = map(int, actual.split("."))
    partes = [m for x in mensajes if (m := COMMIT.match(x.splitlines()[0]))]
    rompe = any(m["rompe"] for m in partes) or any("BREAKING CHANGE" in x for x in mensajes)
    tipos = {m["tipo"] for m in partes}
    if rompe:
        return f"{a + 1}.0.0" if a else f"0.{b + 1}.0"
    if "feat" in tipos:
        return f"{a}.{b + 1}.0"
    return f"{a}.{b}.{c + 1}" if tipos & {"fix", "perf", "security"} else None


def notas(version: str, mensajes: list[str], dia: str) -> str:
    texto = [f"## [{version}] - {dia}"]
    for tipo, titulo in SECCIONES.items():
        lineas = [f"- {m['que']}" for x in mensajes if (m := COMMIT.match(x)) and m["tipo"] == tipo]
        if lineas:
            texto += ["", f"### {titulo}", "", *lineas]
    return "\n".join(texto) + "\n"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--aplicar", action="store_true")
    aplicar = p.parse_args().aplicar
    etiqueta = git("describe", "--tags", "--abbrev=0", "--match", "v[0-9]*")
    rango = [f"{etiqueta}..HEAD"] if etiqueta else []
    mensajes = [x.strip() for x in git("log", *rango, "--no-merges", "--format=%B%x00").split("\0") if x.strip()]
    nueva = siguiente(etiqueta.removeprefix("v") or "0.0.0", mensajes)
    if not nueva:
        print(f"Nada que publicar desde {etiqueta or 'el principio'}.")
        return 0
    texto = notas(nueva, mensajes, f"{date.today():%Y-%m-%d}")
    print(texto)
    if aplicar:
        ruta = RAIZ / "CHANGELOG.md"
        ruta.write_text(ruta.read_text("utf-8").replace("\n## [", f"\n{texto}\n## [", 1), "utf-8", newline="\n")
        for archivo, patron, forma in DONDE:
            archivo.write_text(
                re.sub(patron, forma.format(nueva), archivo.read_text("utf-8"), count=1),
                "utf-8",
                newline="\n",
            )
        # El número también va en uv.lock. Sin esto, el CI falla con --locked.
        subprocess.run(["uv", "lock", "--quiet"], cwd=RAIZ / "backend", check=True)
        print(f"Escrito. Revisa las notas y, si te valen, git tag v{nueva}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
