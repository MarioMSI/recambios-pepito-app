"""PostToolUse. Da formato al archivo editado y pasa los tests que lo cubren.

Si algo falla sale con 2, y el agente recibe el error en el mismo turno. Solo lanza lo relacionado, porque un
hook que tarda se acaba desactivando.
"""

import json
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
BACKEND = RAIZ / "backend"
# Qué tests cubren cada zona. Lo que no aparece aquí lo comprueba el CI.
CUBRE = {
    "devoluciones": "tests/test_devoluciones.py",
    "rag": "tests/test_rag.py",
    "agente": "tests/test_agente.py",
    "llm": "tests/test_modelo_remoto.py",
    "seguridad": "tests/test_ataques.py",
    "mcp_server.py": "tests/test_mcp.py",
    "api.py": "tests/test_api.py",
    "charla.py": "tests/test_api.py",
}


def tests_de(ruta: Path) -> str | None:
    if ruta.is_relative_to(BACKEND / "tests"):
        return str(ruta.relative_to(BACKEND)) if ruta.name.startswith("test_") else None
    if ruta.is_relative_to(BACKEND / "pepito"):
        return CUBRE.get(ruta.relative_to(BACKEND / "pepito").parts[0])
    return None


def pasar(*orden: str) -> str | None:
    r = subprocess.run(["uv", "run", *orden], cwd=BACKEND, capture_output=True, encoding="utf-8", errors="replace")
    return None if r.returncode == 0 else (r.stdout + r.stderr)[-3000:]


def main() -> int:
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    ruta = Path(json.load(sys.stdin).get("tool_input", {}).get("file_path", "")).resolve()
    if ruta.suffix != ".py" or not ruta.is_relative_to(BACKEND) or not ruta.exists():
        return 0
    pasar("ruff", "format", str(ruta))
    fallos = [pasar("ruff", "check", str(ruta))]
    if t := tests_de(ruta):
        fallos.append(pasar("pytest", "-q", "--no-header", "--tb=short", t))
    if texto := "\n".join(f for f in fallos if f):
        print(texto, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
