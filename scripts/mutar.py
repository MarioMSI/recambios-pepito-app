"""Rompe el código a propósito y mira si los tests se enteran.

Un test que sigue en verde con el código roto no prueba nada. Trabaja en copias temporales, así que tu carpeta
no se toca. `uv run --project backend python scripts/mutar.py`
"""

import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1] / "backend"
REGLAS, SERVICIO = "pepito/devoluciones/reglas.py", "pepito/devoluciones/servicio.py"
MUTANTES = [
    ("El plazo pasa a 15 días", REGLAS, "timedelta(days=14)", "timedelta(days=15)"),
    (
        "El límite del plazo se invierte",
        REGLAS,
        "if hoy > p.entregado + PLAZO",
        "if hoy < p.entregado + PLAZO",
    ),
    ("Se admiten piezas montadas", REGLAS, "if p.montada:", "if False:"),
    ("Se ignora la caja", REGLAS, "if not p.embalaje_original:", "if False:"),
    ("Una eléctrica sin caja entra sin aviso", REGLAS, "if p.electrica:\n", "if False:\n"),
    (
        "Cualquiera ve los pedidos de otros",
        SERVICIO,
        "Pedido.usuario_id == usuario.id",
        "Pedido.usuario_id > 0",
    ),
    ("Aprueba un cliente", SERVICIO, "if empleado.rol is not Rol.EMPLEADO:", "if False:"),
    ("Se resuelve dos veces", SERVICIO, "if dev.estado is not EstadoDevolucion.PENDIENTE:", "if False:"),
    ("El stock no vuelve", SERVICIO, "pieza.stock += dev.linea.unidades", "pieza.stock += 0"),
    ("No queda quién aprobó", SERVICIO, "aprobado_por=empleado.email", "aprobado_por=None"),
]


def probar(mutante: tuple[str, str, str, str]) -> tuple[str, bool]:
    nombre, archivo, antes, despues = mutante
    with tempfile.TemporaryDirectory() as d:
        copia = Path(d)
        for x in ("pepito", "tests"):
            shutil.copytree(BACKEND / x, copia / x, ignore=shutil.ignore_patterns("__pycache__"))
        ruta = copia / archivo
        codigo = ruta.read_text("utf-8")
        if antes not in codigo:
            raise SystemExit(f"El mutante «{nombre}» ya no encaja con {archivo}. Actualízalo.")
        ruta.write_text(codigo.replace(antes, despues, 1), "utf-8")
        orden = [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-x",
            "-p",
            "no:cacheprovider",
            "tests/test_devoluciones.py",
        ]
        r = subprocess.run(orden, cwd=copia, capture_output=True)
        if r.returncode not in (0, 1):
            raise SystemExit(f"Los tests no han arrancado con «{nombre}»\n{r.stdout.decode(errors='replace')}")
        return nombre, r.returncode == 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(5) as h:
        resultados = list(h.map(probar, MUTANTES))
    for nombre, cazado in resultados:
        print(f"{'cazado ' if cazado else 'SE ESCAPA'}  {nombre}")
    vivos = sum(not c for _, c in resultados)
    print(f"\n{len(resultados) - vivos} de {len(resultados)} cazados.")
    sys.exit(bool(vivos))
