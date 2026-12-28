"""Contratos de la API. Lo que entra se valida aquí y no más adentro."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

Texto = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1500)]
Nota = Annotated[str, StringConstraints(strip_whitespace=True, max_length=300)]
Ref = Annotated[str, StringConstraints(pattern=r"^[A-Z]{2}-\d{3}$")]


class Entrar(BaseModel):
    persona: Literal["ana", "luis", "pepito"]


class Persona(BaseModel):
    nombre: str
    coche: str | None


class Yo(BaseModel):
    cliente: Persona | None
    empleado: Persona | None
    proveedor: str
    entorno: str


class PiezaSalida(BaseModel):
    ref: str
    nombre: str
    categoria: str
    marca: str
    precio: str
    precio_cent: int
    stock: int
    compatible: bool | None = None


class FichaPieza(PiezaSalida):
    descripcion: str
    datos: dict[str, str]
    electrica: bool
    parecidas: list[PiezaSalida]


class Mensaje(BaseModel):
    mensaje: Texto


class Confirmar(BaseModel):
    si: bool


class Resolver(BaseModel):
    aprobar: bool
    nota: Nota = ""


class DevolucionSalida(BaseModel):
    id: int
    estado: str
    cliente: str
    pedido: str
    ref: str
    pieza: str
    importe: str
    motivo: str
    aviso: str | None
    montada: bool
    embalaje_original: bool
    desde_chat: bool
    creada: datetime
    resuelta: datetime | None
    nota: str | None


class Albaran(BaseModel):
    texto: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]


class LineaAlbaran(BaseModel):
    ref: Ref
    unidades: Annotated[int, Field(ge=1, le=100)]


class AplicarAlbaran(BaseModel):
    lineas: list[LineaAlbaran]


class CambiarFlag(BaseModel):
    activa: bool


class LanzarAtaques(BaseModel):
    defensas: bool


class LecturaFoto(BaseModel):
    """Lo que se ve en la foto. Si no se ve claro, hay que decirlo."""

    pieza: str
    estado: str
    seguro: bool
    duda: str | None = None


class RespuestaFoto(LecturaFoto):
    origen: Literal["modelo", "ejemplo"]
    piezas: list[PiezaSalida]
