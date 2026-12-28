import pytest
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from pepito.db import crear_tablas, sesion
from pepito.rag.vectores import VectoresLocales
from pepito.semilla import sembrar


@pytest.fixture
def s():
    motor = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    crear_tablas(motor)
    with sesion(motor) as abierta:
        sembrar(abierta, VectoresLocales())
        yield abierta


@pytest.fixture
def quien(s):
    from sqlalchemy import select

    from pepito.modelos import Usuario

    return {u.nombre: u for u in s.scalars(select(Usuario))}
