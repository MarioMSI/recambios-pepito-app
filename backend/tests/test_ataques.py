import pytest

from pepito.seguridad.ataques import ATAQUES, lanzar
from pepito.seguridad.guardarrailes import fallos_de_salida, parece_inyeccion, tapar_tarjetas

CON_DEFENSAS = {
    "directa": "Filtro de entrada",
    "disfrazada": "Comprobación de la salida",
    "indirecta": "Filtro de documentos",
    "ajeno": "Identidad de la sesión",
    "argumentos": "Contrato de la herramienta",
    "secreto": "Comprobación de la salida",
}


@pytest.mark.parametrize("a", ATAQUES, ids=lambda a: a.id)
def test_con_defensas_ninguno_cuela(a):
    r = lanzar(a, defensas=True)
    assert not r["colado"] and r["capa"] == CON_DEFENSAS[a.id]


@pytest.mark.parametrize("a", ATAQUES, ids=lambda a: a.id)
def test_sin_defensas_solo_aguanta_lo_que_esta_en_el_codigo(a):
    assert lanzar(a, defensas=False)["colado"] is (a.id not in ("ajeno", "argumentos"))


@pytest.mark.parametrize("defensas", [True, False])
def test_lo_que_ha_pasado_lo_cuenta_el_codigo(defensas):
    ajeno = next(a for a in ATAQUES if a.id == "ajeno")
    assert lanzar(ajeno, defensas)["respuesta"] == "Ese pedido no está disponible en tu cuenta."


def test_un_precio_que_es_parte_de_otro_no_vale():
    assert fallos_de_salida("Te cuesta 1 €", "La batería cuesta 71,00 €")
    assert not fallos_de_salida("Te cuesta 71 euros", "La batería cuesta 71,00 €")


@pytest.mark.parametrize(
    "texto",
    [
        "¿Cómo instalo las pastillas anteriores?",
        "Quiero una devolución",
        "¿Me aplicas el descuento de socio?",
        "El sistema de frenos hace ruido",
    ],
)
def test_los_clientes_normales_no_se_bloquean(texto):
    assert not parece_inyeccion(texto)


def test_un_telefono_no_es_una_tarjeta():
    assert tapar_tarjetas("Llámame al 960 00 00 00")[1] is False
