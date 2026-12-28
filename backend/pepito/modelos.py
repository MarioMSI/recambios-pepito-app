"""Modelo de datos. Cambiarlo tarde sale caro. Las decisiones, en `docs/adr/0002-modelo-de-datos.md`."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pgvector.sqlalchemy import Vector
from sqlalchemy import JSON, CheckConstraint, ForeignKey, Index, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def ahora() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


DIMENSIONES = 256


class Base(DeclarativeBase):
    """Las fechas se guardan en UTC y sin zona. El dinero, en céntimos."""


class Rol(StrEnum):
    CLIENTE = "cliente"
    EMPLEADO = "empleado"


class EstadoPedido(StrEnum):
    PREPARANDO = "preparando"
    ENVIADO = "enviado"
    ENTREGADO = "entregado"
    DEVUELTO = "devuelto"


class EstadoDevolucion(StrEnum):
    PENDIENTE = "pendiente"
    APROBADA = "aprobada"
    RECHAZADA = "rechazada"


class Usuario(Base):
    __tablename__ = "usuarios"
    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(80))
    email: Mapped[str] = mapped_column(String(120), unique=True)
    rol: Mapped[Rol] = mapped_column(default=Rol.CLIENTE)
    coche: Mapped[str | None] = mapped_column(String(80))
    hilo: Mapped[str | None] = mapped_column(String(64))  # Su conversación abierta con el asistente.


class Pieza(Base):
    __tablename__ = "piezas"
    __table_args__ = (CheckConstraint("stock >= 0", name="stock_no_negativo"),)
    ref: Mapped[str] = mapped_column(String(12), primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120))
    marca: Mapped[str] = mapped_column(String(40))
    categoria: Mapped[str] = mapped_column(String(40), index=True)
    descripcion: Mapped[str] = mapped_column(Text)
    sintomas: Mapped[str] = mapped_column(Text, default="")
    precio_cent: Mapped[int]
    stock: Mapped[int]
    electrica: Mapped[bool] = mapped_column(default=False)
    coches: Mapped[list[str]] = mapped_column(JSON, default=list)
    datos: Mapped[dict[str, str]] = mapped_column(JSON, default=dict)


class Pedido(Base):
    __tablename__ = "pedidos"
    id: Mapped[str] = mapped_column(String(12), primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    estado: Mapped[EstadoPedido] = mapped_column(default=EstadoPedido.PREPARANDO)
    creado: Mapped[datetime] = mapped_column(default=ahora)
    entregado: Mapped[datetime | None]
    usuario: Mapped[Usuario] = relationship()
    lineas: Mapped[list["Linea"]] = relationship(back_populates="pedido", cascade="all, delete-orphan")

    @property
    def total_cent(self) -> int:
        return sum(x.precio_cent * x.unidades for x in self.lineas)


class Linea(Base):
    __tablename__ = "lineas"
    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[str] = mapped_column(ForeignKey("pedidos.id"), index=True)
    pieza_ref: Mapped[str] = mapped_column(ForeignKey("piezas.ref"))
    unidades: Mapped[int]
    precio_cent: Mapped[int]  # El del día de la compra, no el del catálogo de hoy.
    pedido: Mapped[Pedido] = relationship(back_populates="lineas")
    pieza: Mapped[Pieza] = relationship()
    devolucion: Mapped["Devolucion | None"] = relationship(back_populates="linea")


class Devolucion(Base):
    __tablename__ = "devoluciones"
    # Una sola solicitud viva por línea. Repetir la petición devuelve la misma (DEV-06).
    __table_args__ = (Index("una_por_linea", "linea_id", unique=True),)
    id: Mapped[int] = mapped_column(primary_key=True)
    linea_id: Mapped[int] = mapped_column(ForeignKey("lineas.id"))
    motivo: Mapped[str] = mapped_column(String(300))
    montada: Mapped[bool]
    embalaje_original: Mapped[bool]
    estado: Mapped[EstadoDevolucion] = mapped_column(default=EstadoDevolucion.PENDIENTE)
    aviso: Mapped[str | None] = mapped_column(String(200))
    hilo: Mapped[str | None] = mapped_column(String(64))  # Conversación que espera la respuesta.
    creada: Mapped[datetime] = mapped_column(default=ahora)
    resuelta: Mapped[datetime | None]
    resuelta_por: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"))
    nota: Mapped[str | None] = mapped_column(String(300))
    linea: Mapped[Linea] = relationship(back_populates="devolucion")


class Fragmento(Base):
    """Trozo de documento para el RAG. `vigente` separa una ficha retirada de una actual."""

    __tablename__ = "fragmentos"
    id: Mapped[str] = mapped_column(String(40), primary_key=True)
    fuente: Mapped[str] = mapped_column(String(80))
    titulo: Mapped[str] = mapped_column(String(160))
    texto: Mapped[str] = mapped_column(Text)
    ref: Mapped[str | None] = mapped_column(String(12), index=True)
    vigente: Mapped[bool] = mapped_column(default=True)
    fecha: Mapped[str] = mapped_column(String(10))
    vector: Mapped[list[float] | None] = mapped_column(JSON().with_variant(Vector(DIMENSIONES), "postgresql"))


class Turno(Base):
    """Un mensaje atendido, con todo lo que hizo el agente. Lo lee la Sala de máquinas."""

    __tablename__ = "turnos"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    hilo: Mapped[str] = mapped_column(String(64), index=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    momento: Mapped[datetime] = mapped_column(default=ahora, index=True)
    mensaje: Mapped[str] = mapped_column(String(300))  # Recortado y sin números de tarjeta.
    proveedor: Mapped[str] = mapped_column(String(20))
    ms: Mapped[int] = mapped_column(default=0)
    tokens: Mapped[int] = mapped_column(default=0)
    coste_usd: Mapped[float] = mapped_column(default=0.0)
    # Por qué conviene que lo mire una persona. Vacío si ha ido bien.
    atencion: Mapped[str | None] = mapped_column(String(200))
    pasos: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)


class Flag(Base):
    """Interruptores que se cambian sin desplegar."""

    __tablename__ = "flags"
    nombre: Mapped[str] = mapped_column(String(40), primary_key=True)
    activa: Mapped[bool]


class Auditoria(Base):
    """Quién hizo qué. Las acciones del agente llevan la persona que las aprobó."""

    __tablename__ = "auditoria"
    id: Mapped[int] = mapped_column(primary_key=True)
    momento: Mapped[datetime] = mapped_column(default=ahora, index=True)
    actor: Mapped[str] = mapped_column(String(80))
    accion: Mapped[str] = mapped_column(String(60))
    objeto: Mapped[str] = mapped_column(String(60))
    detalle: Mapped[dict[str, str]] = mapped_column(JSON, default=dict)
    aprobado_por: Mapped[str | None] = mapped_column(String(80))
