"""Casos de uso de las devoluciones. La identidad llega de la sesión, nunca del mensaje del cliente."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from pepito.devoluciones.reglas import Dictamen, Peticion, valorar
from pepito.modelos import (
    Auditoria,
    Devolucion,
    EstadoDevolucion,
    EstadoPedido,
    Linea,
    Pedido,
    Rol,
    Usuario,
    ahora,
)


class NoDisponible(Exception):
    """El pedido no existe o es de otra persona. El mensaje es el mismo para no dar pistas."""


class YaResuelta(Exception):
    """Alguien la resolvió antes."""


class SinPermiso(Exception):
    """Solo un empleado resuelve devoluciones."""


def _linea(s: Session, usuario: Usuario, pedido_id: str, ref: str) -> Linea:
    linea = s.scalar(
        select(Linea)
        .join(Pedido)
        .where(
            Pedido.id == pedido_id.upper(), Pedido.usuario_id == usuario.id, Linea.pieza_ref == ref.upper()
        )
    )
    if linea is None:
        raise NoDisponible("Ese pedido no está disponible en tu cuenta.")
    return linea


def comprobar(
    s: Session,
    usuario: Usuario,
    pedido_id: str,
    ref: str,
    *,
    montada: bool,
    embalaje_original: bool,
    hoy: datetime | None = None,
) -> Dictamen:
    """Consulta sin escribir nada. El agente la usa antes de pedir confirmación."""
    linea = _linea(s, usuario, pedido_id, ref)
    return valorar(
        Peticion(
            linea.pedido.estado, linea.pedido.entregado, linea.pieza.electrica, montada, embalaje_original
        ),
        hoy or ahora(),
    )


def solicitar(
    s: Session,
    usuario: Usuario,
    pedido_id: str,
    ref: str,
    *,
    motivo: str,
    montada: bool,
    embalaje_original: bool,
    hilo: str | None = None,
    hoy: datetime | None = None,
) -> tuple[Devolucion | None, Dictamen]:
    linea = _linea(s, usuario, pedido_id, ref)
    previa = s.scalar(select(Devolucion).where(Devolucion.linea_id == linea.id))
    if previa:
        return previa, Dictamen(True, "DEV-06", "Ya había una solicitud para esta pieza.", previa.aviso)
    dictamen = comprobar(
        s, usuario, pedido_id, ref, montada=montada, embalaje_original=embalaje_original, hoy=hoy
    )
    if not dictamen.admitida:
        return None, dictamen
    nueva = Devolucion(
        linea=linea,
        motivo=motivo.strip()[:300],
        montada=montada,
        embalaje_original=embalaje_original,
        aviso=dictamen.aviso,
        hilo=hilo,
    )
    s.add(nueva)
    s.flush()
    s.add(
        Auditoria(
            actor=usuario.email,
            accion="devolucion.solicitar",
            objeto=f"DEV-{nueva.id}",
            detalle={"pedido": linea.pedido_id, "ref": linea.pieza_ref},
        )
    )
    return nueva, dictamen


def resolver(
    s: Session, empleado: Usuario, devolucion_id: int, *, aprobar: bool, nota: str = ""
) -> Devolucion:
    if empleado.rol is not Rol.EMPLEADO:
        raise SinPermiso("Solo el mostrador puede resolver devoluciones.")
    dev = s.get(Devolucion, devolucion_id, with_for_update=True)
    if dev is None:
        raise NoDisponible("No existe esa devolución.")
    if dev.estado is not EstadoDevolucion.PENDIENTE:
        raise YaResuelta(f"Ya estaba {dev.estado}.")
    dev.estado = EstadoDevolucion.APROBADA if aprobar else EstadoDevolucion.RECHAZADA
    dev.resuelta, dev.resuelta_por, dev.nota = ahora(), empleado.id, nota.strip()[:300] or None
    if aprobar:
        dev.linea.pieza.stock += dev.linea.unidades
        if len(dev.linea.pedido.lineas) == 1:
            dev.linea.pedido.estado = EstadoPedido.DEVUELTO
    s.add(
        Auditoria(
            actor="pepito" if dev.hilo else empleado.email,
            accion=f"devolucion.{dev.estado}",
            objeto=f"DEV-{dev.id}",
            detalle={"nota": dev.nota or ""},
            aprobado_por=empleado.email,
        )
    )
    return dev
