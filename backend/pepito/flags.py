"""Interruptores. Sirven para lanzar poco a poco y para volver atrás sin desplegar (`docs/release.md`)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from pepito.config import ajustes
from pepito.modelos import Flag

DEFINIDAS: dict[str, tuple[bool, str]] = {
    "defensas": (True, "Guardarraíles de entrada, documentos y salida"),
    "devoluciones": (True, "El asistente puede preparar devoluciones"),
    "averia_modelo": (False, "Avería simulada. El modelo no contesta"),
    "averia_lenta": (False, "Avería simulada. La búsqueda tarda dos segundos"),
    "averia_decision": (False, "Avería simulada. El modelo devuelve argumentos inválidos"),
}


class FlagBloqueada(Exception):
    """En producción no se apagan las defensas ni se simulan averías."""


def leer(s: Session) -> dict[str, bool]:
    guardadas = {f.nombre: f.activa for f in s.scalars(select(Flag))}
    return {k: guardadas.get(k, defecto) for k, (defecto, _) in DEFINIDAS.items()}


def cambiar(s: Session, nombre: str, activa: bool) -> None:
    peligrosa = (nombre == "defensas" and not activa) or (nombre.startswith("averia_") and activa)
    if peligrosa and ajustes().entorno == "produccion":
        raise FlagBloqueada("Este interruptor no se toca en producción.")
    s.merge(Flag(nombre=nombre, activa=activa))
