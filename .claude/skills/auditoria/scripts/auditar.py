"""Análisis estático, secretos y dependencias. Falla si encuentra algo. Lo usa la skill y lo usa el CI."""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[4]
LAB = "seguridad/laboratorio"
CLAVES = re.compile(
    r"sk-(?!demo)[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY"
)
FUERA = {".venv", "node_modules", "dist", "render", "datos", ".git", "__pycache__"}


def orden(*args: str, cwd: Path = RAIZ) -> tuple[bool, str]:
    ejecutable = shutil.which(args[0]) or args[0]
    r = subprocess.run([ejecutable, *args[1:]], cwd=cwd, capture_output=True, encoding="utf-8", errors="replace")
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def estatico() -> tuple[bool, str]:
    return orden(
        "uv",
        "run",
        "--project",
        "backend",
        "ruff",
        "check",
        "--select",
        "S",
        "--ignore",
        "S603,S607",
        "backend/pepito",
        "scripts",
    )


def secretos() -> tuple[bool, str]:
    """Red de seguridad local. En el CI, además, gitleaks mira todo el historial."""
    malos = []
    for f in RAIZ.rglob("*"):
        if f.is_dir() or FUERA & set(f.parts) or f.stat().st_size > 1_000_000 or LAB in f.as_posix():
            continue
        if f.name.startswith(".env"):  # Un .env de trabajo tiene claves y git no lo ve.
            continue
        texto = f.read_text("utf-8", errors="ignore")
        malos += [f"{f.relative_to(RAIZ)}:{i}" for i, x in enumerate(texto.splitlines(), 1) if CLAVES.search(x)]
    return not malos, "\n".join(malos)


def dependencias_python() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as d:
        req = Path(d) / "req.txt"
        bien, texto = orden(
            "uv", "export", "--project", "backend", "--no-dev", "--no-emit-project", "-q", "-o", str(req)
        )
        return (
            orden("uvx", "pip-audit", "-r", str(req), "--disable-pip", "--progress-spinner", "off")
            if bien
            else (False, texto)
        )


def dependencias_web() -> tuple[bool, str]:
    return orden("pnpm", "audit", "--prod", "--audit-level", "high", cwd=RAIZ / "frontend")


PRUEBAS = {
    "Análisis estático": estatico,
    "Secretos en el código": secretos,
    "Dependencias de Python": dependencias_python,
    "Dependencias de la web": dependencias_web,
}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sin-red", action="store_true", help="solo lo que no consulta internet")
    elegidas = dict(list(PRUEBAS.items())[:2]) if p.parse_args().sin_red else PRUEBAS
    with ThreadPoolExecutor() as h:
        resultados = list(zip(elegidas, h.map(lambda f: f(), elegidas.values()), strict=True))
    for nombre, (bien, texto) in resultados:
        print(f"{'bien ' if bien else 'FALLA'}  {nombre}")
        if not bien:
            print(texto[-2500:])
    sys.exit(not all(bien for _, (bien, _) in resultados))
