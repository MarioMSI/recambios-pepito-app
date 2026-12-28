"""Todo lo que exige el CI, en local y a la vez. Si esto pasa, la PR debería salir en verde."""

import argparse
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
B, W = RAIZ / "backend", RAIZ / "frontend"
PASOS = {
    "formato": (B, "uv run ruff format --check . ../scripts ../.claude"),
    "linter": (B, "uv run ruff check . ../scripts ../.claude"),
    "tipos del servidor": (B, "uv run mypy pepito"),
    "tests del servidor": (B, "uv run pytest -q --no-header"),
    "documentación": (B, "uv run python ../scripts/comprobar_docs.py"),
    "tests de la web": (W, "pnpm test"),
    "tipos y compilación de la web": (W, "pnpm build"),
}


def pasar(nombre: str) -> tuple[str, bool, float, str]:
    carpeta, orden = PASOS[nombre]
    ejecutable, *resto = orden.split()
    t = time.perf_counter()
    r = subprocess.run(
        [shutil.which(ejecutable) or ejecutable, *resto],
        cwd=carpeta,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    return nombre, r.returncode == 0, time.perf_counter() - t, r.stdout + r.stderr


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--solo", choices=["servidor", "web"])
    solo = p.parse_args().solo
    elegidos = [n for n, (c, _) in PASOS.items() if not solo or c == (B if solo == "servidor" else W)]
    mal = []
    with ThreadPoolExecutor(4) as h:
        for nombre, bien, s, texto in h.map(pasar, elegidos):
            print(f"{'bien ' if bien else 'FALLA'}  {nombre}  {s:.1f} s", flush=True)
            if not bien:
                mal.append(f"\n{nombre}\n{texto[-3000:]}")
    print(*mal, sep="\n")
    return bool(mal)


if __name__ == "__main__":
    sys.exit(main())
