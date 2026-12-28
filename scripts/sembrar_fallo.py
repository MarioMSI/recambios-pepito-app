"""Crea un repositorio de práctica con un fallo escondido en su historial, para buscarlo con git bisect.

`uv run --project backend python scripts/sembrar_fallo.py ../practica-bisect`
El fallo es de los que pasan una revisión. El único test que lo caza no está en ese historial.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
REGLAS = "pepito/devoluciones/reglas.py"
CAMBIOS = [
    ("docs: explica el arranque", "NOTAS.md", None, "# Notas\n\nArranca con uvicorn.\n"),
    ("docs: añade el horario de la tienda", "NOTAS.md", None, "\nDe lunes a viernes, de 9 a 18 h.\n"),
    ("refactor: aclara el mensaje de fuera de plazo", REGLAS, "Han pasado más de 14 días", "Ya han pasado más de 14 días"),
    ("docs: apunta cómo probar una devolución", "NOTAS.md", None, "\nPrueba con el pedido PP-1001.\n"),
    # Este. Suena a mejora y quita el último día a quien compra.
    ("refactor: compara fechas sin horas en el plazo", REGLAS, "if hoy > p.entregado + PLAZO:", "if hoy.date() >= (p.entregado + PLAZO).date():"),
    ("refactor: acorta el aviso de pieza eléctrica", REGLAS, "Hay que probarla antes de aprobar.", "Probarla antes de aprobar."),
    ("docs: enlaza la política de garantía", "NOTAS.md", None, "\nGarantía, en politicas.json.\n"),
    ("refactor: mensaje de embalaje más claro", REGLAS, "Hace falta el embalaje original.", "Hace falta la caja original."),
    ("docs: apunta el teléfono", "NOTAS.md", None, "\n960 00 00 00\n"),
]  # fmt: skip


def git(carpeta: Path, *args: str) -> str:
    identidad = [
        "-c",
        "user.name=Práctica",
        "-c",
        "user.email=practica@pepito.example",
        "-c",
        "commit.gpgsign=false",
    ]
    r = subprocess.run(["git", *identidad, *args], cwd=carpeta, capture_output=True, encoding="utf-8", check=True)
    return r.stdout.strip()


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("destino", type=Path)
    destino = p.parse_args().destino.resolve()
    if destino.exists():
        print(f"{destino} ya existe. Elige otra carpeta.")
        return 1
    shutil.copytree(RAIZ / "backend" / "pepito", destino / "pepito", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(RAIZ / "scripts" / "bisect.sh", destino / "bisect.sh")
    (destino / ".gitignore").write_text("__pycache__/\n", "utf-8")
    git(destino, "init", "-b", "main")
    git(destino, "add", "-A")
    git(destino, "commit", "-m", "feat: devoluciones")
    git(destino, "tag", "funcionaba")
    for mensaje, archivo, antes, despues in CAMBIOS:
        ruta = destino / archivo
        previo = ruta.read_text("utf-8") if ruta.exists() else ""
        if antes and antes not in previo:
            raise SystemExit(f"El cambio «{mensaje}» ya no encaja. Actualiza este script.")
        ruta.write_text(previo.replace(antes, despues, 1) if antes else previo + despues, "utf-8", newline="\n")
        git(destino, "add", "-A")
        git(destino, "commit", "-m", mensaje)
    print(
        f"Listo en {destino}\n\n"
        "Llega este aviso del mostrador.\n"
        "«Un cliente dice que recibió las pastillas hace justo dos semanas, a esta hora no se han cumplido los\n"
        "14 días y la web no le deja devolverlas. Antes sí dejaba.»\n\n"
        "En la etiqueta `funcionaba` iba bien. En `main`, no. Reprodúcelo con un test y búscalo con git bisect."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
