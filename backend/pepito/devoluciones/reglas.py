"""Reglas de devolución, sin base de datos ni IA. Cada una lleva el código de su criterio en la spec."""

from dataclasses import dataclass
from datetime import datetime, timedelta

from pepito.modelos import EstadoPedido

PLAZO = timedelta(days=14)


@dataclass(frozen=True)
class Peticion:
    estado_pedido: EstadoPedido
    entregado: datetime | None
    electrica: bool
    montada: bool
    embalaje_original: bool


@dataclass(frozen=True)
class Dictamen:
    admitida: bool
    codigo: str
    motivo: str
    aviso: str | None = None  # Lo que el empleado tiene que mirar antes de aprobar.


def valorar(p: Peticion, hoy: datetime) -> Dictamen:
    """Dice si se puede solicitar. Aprobarla siempre es cosa de una persona (DEV-05)."""
    if p.estado_pedido is not EstadoPedido.ENTREGADO or p.entregado is None:
        return Dictamen(False, "DEV-01", "El pedido todavía no consta como entregado.")
    if hoy > p.entregado + PLAZO:
        return Dictamen(False, "DEV-02", "Han pasado más de 14 días desde la entrega.")
    if p.montada:
        texto = (
            "Las piezas eléctricas montadas no se pueden devolver."
            if p.electrica
            else ("La pieza ya se ha montado y solo se admiten sin montar.")
        )
        return Dictamen(False, "DEV-03", texto)
    if not p.embalaje_original:
        if p.electrica:
            # Cambio de requisito 001. Antes se rechazaba sin más.
            return Dictamen(
                True,
                "DEV-07",
                "Admitida para revisión.",
                "Pieza eléctrica sin su embalaje. Hay que probarla antes de aprobar.",
            )
        return Dictamen(False, "DEV-04", "Hace falta el embalaje original.")
    return Dictamen(True, "DEV-05", "Admitida para revisión.")
