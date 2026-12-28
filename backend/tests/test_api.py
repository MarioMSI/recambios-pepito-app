"""La API de verdad, con su base de datos en un archivo temporal."""

import json

import pytest
from fastapi.testclient import TestClient
from langgraph.checkpoint.memory import InMemorySaver

from pepito import charla, db
from pepito.agente.grafo import montar
from pepito.api import app
from pepito.seguridad import sesion as seguridad


@pytest.fixture
def abrir(tmp_path, monkeypatch):
    motor = db.crear_motor(f"sqlite:///{(tmp_path / 'p.db').as_posix()}")
    monkeypatch.setattr(db, "motor", lambda: motor)
    grafo = montar(InMemorySaver())
    monkeypatch.setattr(charla, "grafo", lambda: grafo)
    seguridad._llamadas.clear()
    with TestClient(app):

        def entrar(persona=None):
            c = TestClient(app)
            if persona:
                assert c.post("/api/sesion", json={"persona": persona}).status_code == 200
            return c

        yield entrar
    motor.dispose()


def eventos(r):
    assert r.status_code == 200, r.text
    return [json.loads(x[6:]) for x in r.text.split("\n\n") if x]


def decir(c, texto):
    return eventos(c.post("/api/charla", json={"mensaje": texto}))


def test_la_devolucion_va_del_chat_al_mostrador_y_vuelve(abrir):
    ana, pepito = abrir("ana"), abrir("pepito")
    antes = ana.get("/api/piezas/PF-102").json()["stock"]
    es = decir(ana, "Quiero devolver las pastillas PF-102, sin montar y con la caja")
    assert next(e for e in es if e["tipo"] == "confirmar")["datos"]["pedido"] == "PP-1001"
    assert ana.post("/api/charla", json={"mensaje": "hola"}).status_code == 409
    eventos(ana.post("/api/charla/confirmar", json={"si": True}))
    assert ana.get("/api/charla").json()["espera_mostrador"] is True
    dev = pepito.get("/api/mostrador/devoluciones").json()[0]
    assert (dev["cliente"], dev["estado"], dev["desde_chat"]) == ("Ana", "pendiente", True)
    r = pepito.post(
        f"/api/mostrador/devoluciones/{dev['id']}", json={"aprobar": True, "nota": "Tráela mañana."}
    )
    assert r.json()["estado"] == "aprobada"
    ultimo = ana.get("/api/charla").json()["mensajes"][-1]
    assert ultimo["rol"] == "mostrador" and "Tráela mañana" in ultimo["texto"]
    assert ana.get("/api/piezas/PF-102").json()["stock"] == antes + 1
    assert pepito.post(f"/api/mostrador/devoluciones/{dev['id']}", json={"aprobar": True}).status_code == 409


@pytest.mark.parametrize(
    "ruta", ["/api/mostrador/devoluciones", "/api/maquinas/turnos", "/api/mostrador/registro"]
)
def test_un_cliente_no_entra_en_la_trastienda(abrir, ruta):
    ana = abrir("ana")
    assert ana.get(ruta).status_code == 401
    ana.cookies.set("pepito_mostrador", ana.cookies["pepito_tienda"])  # Bien firmada, pero es de una clienta.
    assert ana.get(ruta).status_code == 401


def test_una_cookie_manipulada_no_vale(abrir):
    c = abrir("ana")
    valor = c.cookies["pepito_tienda"]
    c.cookies.clear()
    c.cookies.set("pepito_tienda", "2" + valor[1:])
    assert c.get("/api/pedidos").status_code == 401


def test_tienda_y_mostrador_a_la_vez_en_el_mismo_navegador(abrir):
    c = abrir("ana")
    yo = c.post("/api/sesion", json={"persona": "pepito"}).json()
    assert (yo["cliente"]["nombre"], yo["empleado"]["nombre"]) == ("Ana", "Pepito")
    assert c.get("/api/pedidos").status_code == c.get("/api/mostrador/registro").status_code == 200


def test_cada_cliente_ve_solo_lo_suyo(abrir):
    ana, luis = abrir("ana"), abrir("luis")
    decir(ana, "hola")
    assert luis.get("/api/charla").json()["mensajes"] == []
    assert {p["id"] for p in luis.get("/api/pedidos").json()} == {"PP-1002", "PP-1004"}


def test_la_traza_llega_a_la_sala_de_maquinas(abrir):
    decir(abrir("ana"), "chirría al frenar")
    c = abrir("pepito")
    t = c.get("/api/maquinas/turnos").json()[0]
    assert [p["nodo"] for p in t["pasos"]][0] == "revisar_entrada"
    assert c.get("/api/maquinas/metricas").json()["turnos"] == 1


def test_una_averia_salta_en_alertas_y_el_cliente_ni_se_entera(abrir):
    ana, c = abrir("ana"), abrir("pepito")
    assert c.put("/api/maquinas/flags/averia_modelo", json={"activa": True}).status_code == 200
    for _ in range(3):
        assert decir(ana, "chirría al frenar")[-1]["tipo"] == "fin"
    assert ana.get("/api/charla").json()["mensajes"][-1]["piezas"]
    assert c.get("/api/maquinas/metricas").json()["alertas"][0]["runbook"] == "docs/runbooks/modelo-caido.md"


def test_con_la_flag_apagada_no_se_solicitan_devoluciones(abrir):
    abrir("pepito").put("/api/maquinas/flags/devoluciones", json={"activa": False})
    es = decir(abrir("ana"), "Quiero devolver las pastillas PF-102, sin montar y con la caja")
    assert not [e for e in es if e["tipo"] == "confirmar"]
    assert "960 00 00 00" in next(e for e in es if e["tipo"] == "mensaje")["mensaje"]["texto"]


def test_hay_un_limite_de_mensajes(abrir):
    ana = abrir("ana")
    codigos = [ana.post("/api/charla", json={"mensaje": "hola"}).status_code for _ in range(21)]
    assert codigos[19] == 200 and codigos[20] == 429


def test_albaran(abrir):
    c = abrir("pepito")
    texto = "Albarán 881\nPF-102 Pastillas x 6\nZZ-999 Cosa x 2\nBT-550 Batería x 900"
    r = c.post("/api/mostrador/albaran", json={"texto": texto}).json()
    assert [(x["ref"], bool(x["problema"])) for x in r] == [
        ("PF-102", False),
        ("ZZ-999", True),
        ("BT-550", True),
    ]
    antes = c.get("/api/piezas/PF-102").json()["stock"]
    malo = {"lineas": [{"ref": "PF-102", "unidades": 6}, {"ref": "ZZ-999", "unidades": 2}]}
    assert c.post("/api/mostrador/albaran/aplicar", json=malo).status_code == 422
    assert c.get("/api/piezas/PF-102").json()["stock"] == antes


def test_la_foto_se_valida_por_contenido(abrir):
    c = abrir("ana")
    assert c.post("/api/foto", files={"archivo": ("a.jpg", b"<script>")}).status_code == 422
    assert c.post("/api/foto", files={"archivo": ("a.png", b"\x89PNG\r\n\x1a\nxx")}).status_code == 503


def test_reiniciar_deja_la_demo_como_el_primer_dia(abrir):
    c = abrir("pepito")
    decir(abrir("ana"), "hola")
    assert c.post("/api/maquinas/reiniciar").status_code == 204
    assert abrir("pepito").get("/api/maquinas/turnos").json() == []


def test_las_fotos_de_ejemplo_se_reconocen_y_las_demas_no(abrir):
    from pathlib import Path

    carpeta = Path(__file__).resolve().parents[2] / "frontend" / "public" / "ejemplos"
    ana = abrir("ana")

    def subir(datos):
        return ana.post("/api/foto", files={"archivo": ("x.jpg", datos)})

    disco = subir((carpeta / "disco.jpg").read_bytes()).json()
    assert (disco["origen"], disco["seguro"], disco["piezas"][0]["ref"]) == ("ejemplo", True, "DF-110")
    borrosa = subir((carpeta / "borrosa.jpg").read_bytes()).json()
    assert borrosa["duda"] and not borrosa["piezas"]
    assert subir(b"\xff\xd8\xff otra foto").status_code == 503
    assert subir(b"<script>alert(1)</script>").status_code == 422
