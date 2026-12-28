"""Qué modelo hace cada tarea y cuánto cuesta. Lo mecánico al barato, lo que lee el cliente al potente."""

import tomllib
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

from pepito.llm.puerto import Uso

Tarea = Literal["decidir", "redactar", "leer_foto"]
NIVEL: dict[Tarea, str] = {"decidir": "rapido", "redactar": "potente", "leer_foto": "potente"}


@lru_cache
def tarifas() -> dict[str, Any]:
    return tomllib.loads((Path(__file__).parent / "tarifas.toml").read_text("utf-8"))


def modelo_para(proveedor: str, tarea: Tarea) -> str:
    return tarifas()[proveedor][NIVEL[tarea]]


def con_coste(uso: Uso) -> Uso:
    """La caché ya viene contada dentro de la entrada, así que se resta antes de aplicar cada precio."""
    p = tarifas()["precios"].get(uso.modelo)
    if p:
        nueva = max(0, uso.entrada - uso.cache)
        uso.usd = (nueva * p["entrada"] + uso.cache * p["cache"] + uso.salida * p["salida"]) / 1_000_000
    return uso
