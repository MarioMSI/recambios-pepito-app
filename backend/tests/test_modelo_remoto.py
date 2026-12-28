"""El adaptador de OpenAI y Anthropic, sin llamar a nadie.

El modelo se sustituye por uno falso. Lo que se le habría enviado se compara con un snapshot, así un cambio
en el prompt se ve en la PR como cualquier otro cambio. Para aceptarlo,
`ACTUALIZAR_SNAPSHOTS=1 uv run pytest`.
"""

import json
import os
from pathlib import Path

import pytest
from langchain_core.language_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda
from pydantic import SecretStr

from pepito.llm.proveedores import CerebroRemoto
from pepito.llm.puerto import Contexto, Decision, Uso
from pepito.llm.router import con_coste, modelo_para

AQUI = Path(__file__).parent / "snapshots"
CONTEXTO = Contexto(
    mensaje="Chirría al frenar",
    historial=[{"rol": "cliente", "texto": "Hola"}, {"rol": "asistente", "texto": "Hola, Ana."}],
    observaciones=[
        {"accion": "buscar_piezas", "piezas": [{"ref": "PF-101", "precio": "39,90 €", "ficha": "x"}]}
    ],
    nombre="Ana",
    coche="Seat Ibiza 1.2 TSI 2015",
)


def comparar(nombre: str, dato: object) -> None:
    ruta, texto = AQUI / f"{nombre}.json", json.dumps(dato, ensure_ascii=False, indent=2) + "\n"
    if os.environ.get("ACTUALIZAR_SNAPSHOTS"):
        ruta.write_text(texto, "utf-8", newline="\n")
    assert texto == ruta.read_text("utf-8"), f"Ha cambiado lo que se envía al modelo. Mira {ruta.name}"


@pytest.fixture
def cerebro(monkeypatch):
    c = CerebroRemoto("openai", SecretStr("no-es-una-clave"))
    c.enviado = []

    def modelo(tarea):
        c.ultimo_uso = Uso(modelo=modelo_para("openai", tarea))
        uso = {"input_tokens": 1000, "output_tokens": 100, "total_tokens": 1100}

        class Falso(GenericFakeChatModel):
            def _stream(self, messages, *a, **k):
                c.enviado = messages
                yield from super()._stream(messages, *a, **k)

            def with_structured_output(self, esquema, **k):
                def contestar(mensajes):
                    c.enviado = mensajes
                    return {"raw": AIMessage("", usage_metadata=uso), "parsed": c.decision}

                return RunnableLambda(contestar)

        return Falso(messages=iter([AIMessage("Son las pastillas, 39,90 €.")]))

    monkeypatch.setattr(c, "_modelo", modelo)
    return c


def test_lo_que_se_envia_para_decidir(cerebro):
    cerebro.decision = Decision(accion="responder", razon="Ya hay piezas")
    assert cerebro.decidir(CONTEXTO).accion == "responder"
    comparar("decidir", [[m.type, m.content] for m in cerebro.enviado])


def test_lo_que_se_envia_para_redactar(cerebro):
    assert "".join(cerebro.redactar(CONTEXTO)) == "Son las pastillas, 39,90 €."
    comparar("redactar", [[m.type, m.content] for m in cerebro.enviado])


def test_el_coste_sale_de_los_tokens_y_la_tarifa(cerebro):
    cerebro.decision = Decision(accion="responder", razon="")
    cerebro.decidir(CONTEXTO)
    esperado = con_coste(Uso(modelo=cerebro.ultimo_uso.modelo, entrada=1000, salida=100)).usd
    assert cerebro.ultimo_uso.usd == pytest.approx(esperado) and esperado > 0


def test_la_cache_abarata_la_entrada():
    m = modelo_para("anthropic", "redactar")
    sin, con = con_coste(Uso(m, entrada=10_000)), con_coste(Uso(m, entrada=10_000, cache=9_000))
    assert con.usd < sin.usd / 2


def test_si_el_modelo_no_cumple_el_esquema_se_nota(cerebro):
    cerebro.decision = None
    with pytest.raises(ValueError, match="decisión válida"):
        cerebro.decidir(CONTEXTO)
