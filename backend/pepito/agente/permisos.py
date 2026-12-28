"""Cuánta autonomía tiene cada acción. El modelo no puede cambiar esta tabla."""

import re
from enum import StrEnum

from pepito.llm.puerto import Accion, Decision


class Riesgo(StrEnum):
    LIBRE = "libre"  # Solo lee datos del propio cliente.
    CONFIRMA_CLIENTE = "confirma_cliente"  # Escribe algo que se puede deshacer.
    APRUEBA_EMPLEADO = "aprueba_empleado"  # Mueve dinero o existencias. El agente no tiene esa herramienta.


TABLA: dict[Accion, Riesgo] = {
    "buscar_piezas": Riesgo.LIBRE,
    "consultar_pedidos": Riesgo.LIBRE,
    "consultar_politica": Riesgo.LIBRE,
    "preguntar": Riesgo.LIBRE,
    "responder": Riesgo.LIBRE,
    "solicitar_devolucion": Riesgo.CONFIRMA_CLIENTE,
}
MAX_PASOS = 4


class LlamadaInvalida(ValueError):
    """La propuesta del modelo no cumple el contrato y no se ejecuta."""


def validar(d: Decision) -> Riesgo:
    """Comprueba los argumentos antes de ejecutar nada."""
    if d.pedido is not None and not re.fullmatch(r"PP-\d{4}", d.pedido):
        raise LlamadaInvalida("El número de pedido no tiene el formato correcto")
    if d.ref is not None and not re.fullmatch(r"[A-Z]{2}-\d{3}", d.ref):
        raise LlamadaInvalida("La referencia no tiene el formato correcto")
    if d.accion == "solicitar_devolucion" and None in (d.pedido, d.ref, d.montada, d.embalaje_original):
        raise LlamadaInvalida("Faltan datos para solicitar la devolución")
    if d.accion in ("buscar_piezas", "consultar_politica") and not (d.consulta or "").strip():
        raise LlamadaInvalida("La búsqueda está vacía")
    return TABLA[d.accion]
