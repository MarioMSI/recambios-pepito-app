"""Métricas de los últimos turnos. Salen de los datos guardados, no de un contador aparte."""

import time
from collections.abc import Callable
from datetime import timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from pepito.modelos import Turno, ahora


def percentil(valores: list[int], p: float) -> int:
    orden = sorted(valores)
    return orden[min(len(orden) - 1, round(p * (len(orden) - 1)))] if orden else 0


def usos(t: Turno) -> list[dict[str, Any]]:
    return [p["detalle"] for p in t.pasos if p.get("detalle", {}).get("uso")]


def resumen(s: Session, horas: int = 24) -> dict[str, Any]:
    turnos = list(
        s.scalars(
            select(Turno).where(Turno.momento >= ahora() - timedelta(hours=horas)).order_by(Turno.momento)
        )
    )
    n = len(turnos) or 1
    por_nodo: dict[str, list[int]] = {}
    for t in turnos:
        for p in t.pasos:
            por_nodo.setdefault(p["nodo"], []).append(p["ms"])
    return {
        "turnos": len(turnos),
        "p50_ms": percentil([t.ms for t in turnos], 0.5),
        "p95_ms": percentil([t.ms for t in turnos], 0.95),
        "coste_usd": round(sum(t.coste_usd for t in turnos), 5),
        "coste_medio_usd": round(sum(t.coste_usd for t in turnos) / n, 6),
        "tokens": sum(t.tokens for t in turnos),
        "respaldo": round(sum(any(u["respaldo"] for u in usos(t)) for t in turnos) / n, 3),
        "invalidas": sum(any(p.get("detalle", {}).get("invalida") for p in t.pasos) for t in turnos),
        "atencion": sum(t.atencion is not None for t in turnos),
        "por_nodo": {k: percentil(v, 0.5) for k, v in por_nodo.items()},
        "serie": [{"id": t.id, "ms": t.ms, "atencion": t.atencion is not None} for t in turnos[-40:]],
    }


def reloj() -> Callable[[], int]:
    inicio = time.perf_counter()
    return lambda: round((time.perf_counter() - inicio) * 1000)
