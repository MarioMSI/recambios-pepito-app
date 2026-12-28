"""Servidor MCP mínimo. Deja que Claude Code u otro cliente consulte la tienda.

Solo lee. Las devoluciones no están aquí a propósito, porque un cliente MCP no tiene la sesión del comprador.
Arrancar con `uv run python -m pepito.mcp_server`.
"""

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

from pepito import consultas

servidor = MCPServer("pepito", instructions="Catálogo y condiciones de Recambios Pepito. Solo lectura.")
LEE = ToolAnnotations(read_only_hint=True, open_world_hint=False)


@servidor.tool(annotations=LEE)
def buscar_piezas(consulta: str, coche: str = "") -> list[dict]:
    """Busca recambios por síntoma o nombre. `coche` es opcional, por ejemplo «Seat Ibiza 1.2 TSI 2015»."""
    return consultas.piezas(consulta, coche)


@servidor.tool(annotations=LEE)
def ver_condiciones(tema: str) -> list[str]:
    """Condiciones de la tienda sobre envíos, devoluciones, garantía, montaje o contacto."""
    return consultas.condiciones(tema)


if __name__ == "__main__":
    servidor.run()
