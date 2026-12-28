"""Conexión y sesiones. PostgreSQL en Docker, SQLite para el aula sin Docker y para los tests."""

from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

from sqlalchemy import Engine, create_engine, event, text
from sqlalchemy.orm import Session, sessionmaker

from pepito.config import ajustes
from pepito.modelos import Base


def crear_motor(url: str) -> Engine:
    if not url.startswith("sqlite"):
        return create_engine(url, pool_pre_ping=True)
    ruta = url.removeprefix("sqlite:///")
    if ruta and ruta != ":memory:":
        Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    motor = create_engine(url, connect_args={"check_same_thread": False})

    @event.listens_for(motor, "connect")
    def _claves_foraneas(conexion, _registro) -> None:  # SQLite no las comprueba si no se le pide.
        conexion.execute("PRAGMA foreign_keys=ON")

    return motor


@lru_cache
def motor() -> Engine:
    return crear_motor(ajustes().base_datos)


def crear_tablas(destino: Engine | None = None) -> None:
    destino = destino or motor()
    if destino.dialect.name == "postgresql":
        with destino.begin() as c:
            c.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(destino)


@contextmanager
def sesion(destino: Engine | None = None) -> Iterator[Session]:
    """Una transacción. Confirma al salir y deshace si algo falla."""
    s = sessionmaker(destino or motor(), expire_on_commit=False)()
    try:
        yield s
        s.commit()
    except Exception:
        s.rollback()
        raise
    finally:
        s.close()
