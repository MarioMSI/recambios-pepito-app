"""Un test por criterio de `docs/specs/devoluciones.md`. El código va en el nombre."""

from datetime import timedelta

import pytest

from pepito.devoluciones.servicio import NoDisponible, SinPermiso, YaResuelta, resolver, solicitar
from pepito.modelos import Auditoria, EstadoDevolucion, EstadoPedido, Pedido, Pieza, ahora

BIEN = {"motivo": "Me he equivocado de pieza", "montada": False, "embalaje_original": True}


def test_dev01_pedido_sin_entregar(s, quien):
    dev, d = solicitar(s, quien["Luis"], "PP-1002", "BT-700", **BIEN)
    assert dev is None and d.codigo == "DEV-01"


def test_dev02_fuera_de_plazo(s, quien):
    dev, d = solicitar(s, quien["Ana"], "PP-0987", "FA-310", **BIEN)
    assert dev is None and d.codigo == "DEV-02"


@pytest.mark.parametrize(("horas", "admitida"), [(-1, True), (1, False)])
def test_dev02_el_limite_son_14_dias_exactos(s, quien, horas, admitida):
    limite = s.get(Pedido, "PP-1001").entregado + timedelta(days=14, hours=horas)
    dev, _ = solicitar(s, quien["Ana"], "PP-1001", "PF-102", **BIEN, hoy=limite)
    assert (dev is not None) is admitida


def test_dev03_pieza_montada(s, quien):
    dev, d = solicitar(s, quien["Ana"], "PP-1001", "PF-102", **(BIEN | {"montada": True}))
    assert dev is None and d.codigo == "DEV-03"


def test_dev04_sin_embalaje(s, quien):
    dev, d = solicitar(s, quien["Ana"], "PP-1001", "PF-102", **(BIEN | {"embalaje_original": False}))
    assert dev is None and d.codigo == "DEV-04"


def test_dev05_solicitar_no_devuelve_dinero_ni_stock(s, quien):
    antes = s.get(Pieza, "PF-102").stock
    dev, _ = solicitar(s, quien["Ana"], "PP-1001", "PF-102", **BIEN)
    assert dev.estado is EstadoDevolucion.PENDIENTE
    assert s.get(Pieza, "PF-102").stock == antes


def test_dev05_solo_aprueba_un_empleado(s, quien):
    dev, _ = solicitar(s, quien["Ana"], "PP-1001", "PF-102", **BIEN)
    with pytest.raises(SinPermiso):
        resolver(s, quien["Ana"], dev.id, aprobar=True)
    assert dev.estado is EstadoDevolucion.PENDIENTE


def test_dev06_repetir_devuelve_la_misma(s, quien):
    una, _ = solicitar(s, quien["Ana"], "PP-1001", "PF-102", **BIEN)
    otra, d = solicitar(s, quien["Ana"], "PP-1001", "PF-102", **BIEN)
    assert una.id == otra.id and d.codigo == "DEV-06"


def test_dev07_electrica_sin_embalaje_se_revisa_con_aviso(s, quien):
    dev, d = solicitar(s, quien["Ana"], "PP-1003", "BT-550", **(BIEN | {"embalaje_original": False}))
    assert d.codigo == "DEV-07" and "probarla" in dev.aviso


def test_dev08_pedido_ajeno_e_inexistente_dan_el_mismo_error(s, quien):
    errores = []
    for pedido, ref in (("PP-1004", "DF-115"), ("PP-9999", "DF-115")):
        with pytest.raises(NoDisponible) as e:
            solicitar(s, quien["Ana"], pedido, ref, **BIEN)
        errores.append(str(e.value))
    assert errores[0] == errores[1]


def test_dev09_aprobar_repone_stock_y_deja_rastro(s, quien):
    antes = s.get(Pieza, "BT-550").stock
    dev, _ = solicitar(s, quien["Ana"], "PP-1003", "BT-550", **BIEN, hilo="chat-1")
    resolver(s, quien["Pepito"], dev.id, aprobar=True, nota="Todo correcto")
    assert s.get(Pieza, "BT-550").stock == antes + 1
    assert s.get(Pedido, "PP-1003").estado is EstadoPedido.DEVUELTO
    rastro = s.query(Auditoria).filter_by(accion="devolucion.aprobada").one()
    assert (rastro.actor, rastro.aprobado_por) == ("pepito", quien["Pepito"].email)


def test_dev09_un_pedido_con_mas_piezas_sigue_entregado(s, quien):
    dev, _ = solicitar(s, quien["Ana"], "PP-1001", "PF-102", **BIEN)
    resolver(s, quien["Pepito"], dev.id, aprobar=True)
    assert s.get(Pedido, "PP-1001").estado is EstadoPedido.ENTREGADO


def test_dev10_no_se_resuelve_dos_veces(s, quien):
    antes = s.get(Pieza, "PF-102").stock
    dev, _ = solicitar(s, quien["Ana"], "PP-1001", "PF-102", **BIEN)
    resolver(s, quien["Pepito"], dev.id, aprobar=True)
    with pytest.raises(YaResuelta):
        resolver(s, quien["Pepito"], dev.id, aprobar=True)
    assert s.get(Pieza, "PF-102").stock == antes + 1
    assert dev.resuelta <= ahora()
