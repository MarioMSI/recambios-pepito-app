"""Lo que SQLite no puede probar. Solo corre con PEPITO_PRUEBAS_POSTGRES, que es como lo lanza el CI.

Borra las tablas de esa base de datos, así que nunca apuntes a una con datos.
"""

import os

import pytest
from fastapi.testclient import TestClient

from pepito import charla, config, db
from pepito.modelos import Base
from pepito.seguridad import sesion as seguridad

URL = os.environ.get("PEPITO_PRUEBAS_POSTGRES", "")
pytestmark = pytest.mark.skipif(not URL, reason="Falta PEPITO_PRUEBAS_POSTGRES")


@pytest.fixture
def cliente(monkeypatch):
    a = config.Ajustes(base_datos=URL, proveedor="aula")
    motor = db.crear_motor(URL)
    monkeypatch.setattr(db, "motor", lambda: motor)
    monkeypatch.setattr(charla, "ajustes", lambda: a)
    charla._guardado.cache_clear(), charla.grafo.cache_clear(), seguridad._llamadas.clear()
    Base.metadata.drop_all(motor)
    from pepito.api import app

    with TestClient(app) as c:
        yield c
    charla._guardado().conn.close()
    charla._guardado.cache_clear(), charla.grafo.cache_clear()
    motor.dispose()


def test_la_conversacion_entera_con_pgvector_y_checkpoints(cliente):
    cliente.post("/api/sesion", json={"persona": "ana"})
    r = cliente.post("/api/charla", json={"mensaje": "No me arranca por las mañanas"})
    assert "BT-5" in r.text
    cliente.post(
        "/api/charla", json={"mensaje": "Quiero devolver las pastillas PF-102, sin montar y con caja"}
    )
    # Se olvida el grafo, como si el servidor se reiniciara. Lo pendiente tiene que seguir ahí.
    charla.grafo.cache_clear()
    assert cliente.get("/api/charla").json()["pendiente"]["ref"] == "PF-102"
    cliente.post("/api/charla/confirmar", json={"si": True})
    cliente.post("/api/sesion", json={"persona": "pepito"})
    dev = cliente.get("/api/mostrador/devoluciones").json()[0]
    r = cliente.post(f"/api/mostrador/devoluciones/{dev['id']}", json={"aprobar": True, "nota": "Vale"})
    assert r.json()["estado"] == "aprobada"
    assert cliente.get("/api/charla").json()["mensajes"][-1]["rol"] == "mostrador"
