import pytest

from pepito.catalogo.coches import Coche, es_compatible, leer_coche
from pepito.modelos import Pieza
from pepito.rag.buscador import buscar
from pepito.rag.vectores import VectoresLocales

V = VectoresLocales()
IBIZA = leer_coche("tengo un Seat Ibiza 1.2 TSI de 2015")


@pytest.mark.parametrize(
    ("frase", "ref"),
    [
        ("no me arranca por las mañanas", "BT-500"),
        ("chirría al frenar", "PF-101"),
        ("el volante vibra cuando freno", "DF-110"),
        ("rebota en los baches", "AM-820"),
        ("el limpiaparabrisas deja rayas", "ES-710"),
        ("huele mal el aire acondicionado", "FH-330"),
    ],
)
def test_encuentra_la_pieza_por_el_sintoma(s, frase, ref):
    assert ref in [h.ref for h in buscar(s, frase, V, coche=IBIZA).usados]


def test_criterio_de_exito_1_del_brief(s):
    """De diez síntomas habituales, en al menos ocho la primera pieza es la buena."""
    esperado = {
        "no me arranca por las mañanas": "BT",
        "chirría al frenar": "PF",
        "el volante vibra cuando freno": "DF",
        "rebota en los baches": "AM",
        "el limpiaparabrisas deja rayas": "ES",
        "huele mal el aire acondicionado": "FH",
        "se ha fundido una luz de cruce": "LH",
        "toca cambiar el aceite": "AC",
        "el motor va a tirones": "BJ",
        "hay que cambiar la correa de distribución": "CD",
    }
    primeras = {f: next((h.ref or "" for h in buscar(s, f, V, coche=IBIZA).usados), "") for f in esperado}
    malas = {f: r for f, r in primeras.items() if not r.startswith(esperado[f])}
    assert len(malas) <= 2, malas


def test_la_ficha_retirada_se_descarta_con_motivo(s):
    r = buscar(s, "batería BT-500 start-stop", V)
    assert "CAT-BT500-2019" not in [h.id for h in r.usados]
    assert any(h.id == "CAT-BT500-2019" and "retirada" in m for h, m in r.descartados)


def test_no_ofrece_piezas_de_otro_coche(s):
    r = buscar(s, "discos de freno delanteros", V, coche=IBIZA)
    assert "DF-115" not in [h.ref for h in r.usados]
    assert any(h.ref == "DF-115" for h, _ in r.descartados)


def test_dice_que_no_sabe(s):
    assert not buscar(s, "receta de paella valenciana", V).suficiente


def test_el_precio_no_sale_del_rag(s):
    assert all("€" not in h.texto for h in buscar(s, "amortiguadores delanteros", V).usados)
    assert s.get(Pieza, "AM-810").precio_cent == 5900


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("un ibiza del 2015", Coche("Seat Ibiza", 2015)),
        ("Golf 1,4 TSI", Coche("VW Golf", None, "1.4 TSI")),
        ("una furgoneta", None),
    ],
)
def test_lee_el_coche(texto, esperado):
    assert leer_coche(texto) == esperado


@pytest.mark.parametrize(
    ("compatible", "coche", "vale"),
    [
        ("Seat Ibiza 2012-2017, VW Polo 2010-2017", Coche("Seat Ibiza", 2015), True),
        ("Seat Ibiza 2012-2017, VW Polo 2010-2017", Coche("Seat Ibiza", 2020), False),
        ("Seat Ibiza 2012-2017", Coche("Seat Ibiza"), None),
        ("Seat, VW y Skoda", Coche("VW Golf"), True),
        ("Seat Ibiza y VW Polo 1.0-1.2 TSI", Coche("Seat Ibiza", 2015, "1.6 TDI"), False),
        ("Faros H7", Coche("VW Golf"), None),
    ],
)
def test_compatibilidad(compatible, coche, vale):
    assert es_compatible(compatible, coche) is vale
