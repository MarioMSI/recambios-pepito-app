"""La documentación se comprueba como el código. Solo usa la biblioteca estándar, porque lo lanza un hook.

Mira que existan los archivos que se citan y los enlaces, que `.env.example` y `config.py` tengan las mismas
variables, que cada criterio de una spec tenga su test y que el mapa del código no se deje ningún módulo.
"""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
FUERA = {".venv", "node_modules", "dist", "render", "datos", ".git"}
RUTA = re.compile(
    r"`((?:backend|frontend|docs|scripts|seguridad|\.claude|\.github|blender)/[\w./*-]+"
    r"|[A-Z]+\.md|\.mcp\.json|\.env\.example|\.gitignore|compose(?:\.prod)?\.yaml)`"
)
ENLACE = re.compile(r"\]\((?!https?:|#|mailto:)([^)\s#]+)[^)]*\)")


def documentos() -> list[Path]:
    return [f for f in RAIZ.rglob("*.md") if not FUERA & set(f.relative_to(RAIZ).parts)]


def rutas_rotas() -> list[str]:
    mal = []
    for f in documentos():
        texto, donde = f.read_text("utf-8"), f.relative_to(RAIZ).as_posix()
        texto = re.sub(r"```.*?```", "", texto, flags=re.S)
        for r in RUTA.findall(texto):
            existe = any(RAIZ.glob(r)) if "*" in r else any((b / r).exists() for b in (RAIZ, RAIZ / "backend/pepito"))
            if not existe and "AAAA" not in r:
                mal.append(f"{donde} cita {r}, que no existe")
        mal += [f"{donde} enlaza {e}, que no existe" for e in ENLACE.findall(texto) if not (f.parent / e).exists()]
    return mal


def cobertura() -> list[str]:
    filas = [x for x in (RAIZ / "docs/cobertura.md").read_text("utf-8").splitlines() if re.match(r"\| S\d", x)]
    return [f"docs/cobertura.md, sin cubrir. {x[:90]}" for x in filas if not x.rstrip().endswith(("✅ |", "🟡 |"))]


def variables() -> list[str]:
    config = (RAIZ / "backend/pepito/config.py").read_text("utf-8")
    codigo = {f"PEPITO_{x.upper()}" for x in re.findall(r"^    (\w+): (?!.*ConfigDict)", config, re.M)}
    ejemplo = set(re.findall(r"^#? ?(PEPITO_\w+)=", (RAIZ / ".env.example").read_text("utf-8"), re.M))
    return [f".env.example no tiene {v}" for v in sorted(codigo - ejemplo)] + [
        f".env.example tiene {v}, que ya no se usa" for v in sorted(ejemplo - codigo)
    ]


def criterios() -> list[str]:
    tests = "\n".join(f.read_text("utf-8") for f in (RAIZ / "backend/tests").glob("test_*.py"))
    mal = []
    for spec in (RAIZ / "docs/specs").glob("*.md"):
        for codigo in sorted(set(re.findall(r"^\| ([A-Z]{3}-\d{2}) \|", spec.read_text("utf-8"), re.M))):
            if f"test_{codigo.lower().replace('-', '')}" not in tests:
                mal.append(f"{codigo} está en {spec.name} y no tiene test")
    return mal


def mapa() -> list[str]:
    texto = (RAIZ / "docs/mapa-del-codigo.md").read_text("utf-8")
    base = RAIZ / "backend/pepito"
    modulos = [f.relative_to(base).as_posix() for f in base.rglob("*.py") if f.name != "__init__.py"]
    return [f"docs/mapa-del-codigo.md no nombra {m}" for m in sorted(modulos) if m not in texto]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    mal = [*rutas_rotas(), *cobertura(), *variables(), *criterios(), *mapa()]
    print("\n".join(mal) or f"Documentación al día. {len(documentos())} archivos comprobados.")
    sys.exit(bool(mal))
