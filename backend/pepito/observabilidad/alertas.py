"""Cuándo avisar y qué runbook abrir. Una alerta sin runbook no entra aquí."""

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class Alerta:
    nombre: str
    motivo: str
    runbook: str


def activas(m: dict[str, Any], coste_maximo: float) -> list[dict[str, str]]:
    reglas = [
        (
            m["respaldo"] > 0.2,
            Alerta(
                "El modelo falla",
                f"{m['respaldo']:.0%} de los turnos ha usado el respaldo",
                "docs/runbooks/modelo-caido.md",
            ),
        ),
        (
            m["p95_ms"] > 6000 or m["por_nodo"].get("ejecutar", 0) > 1500,
            Alerta("Va lento", f"p95 de {m['p95_ms']} ms", "docs/runbooks/lentitud.md"),
        ),
        (
            m["invalidas"] >= 3,
            Alerta(
                "Decisiones inválidas",
                f"{m['invalidas']} llamadas rechazadas por el contrato",
                "docs/runbooks/decisiones-invalidas.md",
            ),
        ),
        (
            m["coste_medio_usd"] > coste_maximo / 2,
            Alerta(
                "Coste alto", f"{m['coste_medio_usd']:.4f} USD de media por turno", "docs/runbooks/coste.md"
            ),
        ),
    ]
    return [asdict(a) for salta, a in reglas if salta and m["turnos"] >= 3]
