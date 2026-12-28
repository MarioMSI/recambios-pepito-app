import pytest
from mcp import Client

from pepito import consultas, mcp_server


@pytest.fixture
def preparado(s, monkeypatch):
    from contextlib import nullcontext

    monkeypatch.setattr(consultas, "preparar", lambda: None)
    monkeypatch.setattr(consultas, "sesion", lambda: nullcontext(s))


async def test_el_servidor_mcp_busca_y_solo_lee(preparado):
    async with Client(mcp_server.servidor) as c:
        herramientas = (await c.list_tools()).tools
        assert {h.name for h in herramientas} == {"buscar_piezas", "ver_condiciones"}
        assert all(h.annotations.read_only_hint for h in herramientas)
        r = await c.call_tool("buscar_piezas", {"consulta": "chirría al frenar", "coche": "Seat Ibiza 2015"})
        assert "PF-10" in str(r.structured_content)
