"""Valida una ficha, prueba que el buscador la encuentra y, solo si se pide, la añade al catálogo."""

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[4]
CATALOGO = RAIZ / "backend" / "pepito" / "catalogo" / "fichas.json"


def fallos(ficha: dict, todas: list[dict]) -> list[str]:
    hechos, mal = ficha.get("hechos", {}), []
    if not re.fullmatch(r"[A-Z]{2}-\d{3}", ficha.get("ref", "")):
        mal.append("La referencia tiene que ser como BT-560")
    if any(f["ref"] == ficha.get("ref") for f in todas):
        mal.append(f"{ficha['ref']} ya está en el catálogo")
    if ficha.get("categoria") not in (categorias := sorted({f["categoria"] for f in todas})):
        mal.append(f"Categoría desconocida. Hay {', '.join(categorias)}")
    if len(ficha.get("nombre", "")) < 5 or len(ficha.get("texto", "")) < 30:
        mal.append("Falta el nombre o la descripción es demasiado corta")
    if not re.fullmatch(r"\d{1,3}(\.\d{3})*,\d{2} €", hechos.get("precio", "")):
        mal.append("El precio tiene que ser como 129,00 €")
    if not re.fullmatch(r"\d+ uds?", hechos.get("stock", "")):
        mal.append("Las existencias tienen que ser como 4 uds")
    if not hechos.get("compatible"):
        mal.append("Falta para qué coches vale. Si es universal, pon Universal")
    return mal


def puesto(ficha: dict, busca: str) -> int | None:
    """En qué puesto sale la pieza al buscar el síntoma, en una base de datos en memoria."""
    from pepito.db import crear_tablas, sesion
    from pepito.modelos import Fragmento
    from pepito.rag.buscador import buscar
    from pepito.rag.vectores import VectoresLocales
    from pepito.semilla import sembrar
    from sqlalchemy import create_engine
    from sqlalchemy.pool import StaticPool

    motor, vec = create_engine("sqlite://", poolclass=StaticPool), VectoresLocales()
    crear_tablas(motor)
    with sesion(motor) as s:
        sembrar(s, vec)
        titulo = f"{ficha['ref']} · {ficha['nombre']}"
        texto = f"{ficha['texto']} Compatible con: {ficha['hechos']['compatible']}"
        s.add(
            Fragmento(id="NUEVA", fuente="catálogo", titulo=titulo, texto=texto, ref=ficha["ref"],
                      fecha="hoy", vector=vec([f"{titulo}. {texto}"])[0])
        )  # fmt: skip
        s.flush()
        refs = [h.ref for h in buscar(s, busca, vec, cuantos=6).usados]
    return refs.index(ficha["ref"]) + 1 if ficha["ref"] in refs else None


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ficha", type=Path)
    p.add_argument("--busca", required=True, help="el síntoma con el que debería salir")
    p.add_argument("--guardar", action="store_true")
    a = p.parse_args()
    ficha, datos = json.loads(a.ficha.read_text("utf-8")), json.loads(CATALOGO.read_text("utf-8"))
    if mal := fallos(ficha, datos["fichas"]):
        print("No se puede dar de alta.", *mal, sep="\n- ")
        return 1
    if (n := puesto(ficha, a.busca)) is None:
        print(f"La ficha es válida, pero al buscar «{a.busca}» no aparece. Revisa la descripción.")
        return 1
    print(f"Ficha válida. Al buscar «{a.busca}» sale en el puesto {n}.")
    if a.guardar:
        nueva = {"id": f"CAT-{ficha['ref'].replace('-', '')}", **ficha}
        nueva |= {"vigente": True, "fecha": f"{date.today():%Y-%m}", "fuente": "catálogo"}
        datos["fichas"].append(nueva)
        CATALOGO.write_text(json.dumps(datos, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n")
        print("Guardada en el catálogo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
