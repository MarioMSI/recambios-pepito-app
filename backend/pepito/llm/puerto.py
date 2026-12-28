"""Contrato de los modelos y tipos que comparten todos."""

from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any, Literal, Protocol

from pydantic import BaseModel, Field

Accion = Literal[
    "buscar_piezas",
    "consultar_pedidos",
    "consultar_politica",
    "solicitar_devolucion",
    "preguntar",
    "responder",
]


class Decision(BaseModel):
    """Siguiente paso del agente. El modelo propone y `agente/permisos.py` decide si se hace."""

    accion: Accion
    razon: str = Field(description="Por qué este paso, en una frase corta")
    consulta: str | None = Field(None, description="Qué buscar, con las palabras del cliente")
    coche: str | None = Field(None, description="Modelo, motor y año, solo si el cliente los ha dicho")
    pedido: str | None = Field(None, description="Número de pedido, con el formato PP-1001")
    ref: str | None = Field(None, description="Referencia de la pieza, con el formato PF-102")
    motivo: str | None = Field(None, description="Motivo de la devolución")
    montada: bool | None = Field(None, description="Si la pieza se ha montado. Vacío si no lo ha dicho")
    embalaje_original: bool | None = Field(None, description="Si conserva la caja. Vacío si no lo ha dicho")
    pregunta: str | None = Field(None, description="Pregunta para el cliente cuando falta un dato")


@dataclass
class Uso:
    modelo: str = "aula"
    entrada: int = 0
    cache: int = 0
    salida: int = 0
    usd: float = 0.0


@dataclass
class Contexto:
    """Lo único que ve el modelo."""

    mensaje: str
    historial: list[dict[str, Any]] = field(default_factory=list)
    observaciones: list[dict] = field(default_factory=list)
    nombre: str = ""
    coche: str | None = None


class Cerebro(Protocol):
    proveedor: str
    ultimo_uso: Uso

    def decidir(self, c: Contexto) -> Decision: ...

    def redactar(self, c: Contexto) -> Iterator[str]: ...
