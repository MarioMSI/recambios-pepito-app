"""Cuánto contexto ocupa lo mismo como servidor MCP y como skill con línea de comandos.

Los tokens son una estimación de cuatro caracteres por token. Vale para comparar, no para facturar.
"""

import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

from mcp import Client
from pepito.mcp_server import servidor

SKILL = """name: consultar-pepito
description: Busca recambios y condiciones de Recambios Pepito. Úsala cuando pregunten por piezas o envíos."""
CUERPO = 'uv run python -m pepito.cli piezas "síntoma" --coche "modelo"\nuv run python -m pepito.cli condiciones "tema"'
BACKEND = Path(__file__).resolve().parents[1] / "backend"
PREGUNTA = "chirría al frenar"


def tokens(texto: str) -> int:
    return round(len(texto) / 4)


async def medir_mcp() -> tuple[int, int]:
    async with Client(servidor) as c:
        definiciones = [h.model_dump(exclude_none=True, by_alias=True) for h in (await c.list_tools()).tools]
        r = await c.call_tool("buscar_piezas", {"consulta": PREGUNTA})
    respuesta = "".join(getattr(x, "text", "") for x in r.content)
    return tokens(json.dumps(definiciones, ensure_ascii=False)), tokens(respuesta)


def medir_cli() -> tuple[int, int, int]:
    orden = [sys.executable, "-m", "pepito.cli", "piezas", PREGUNTA]
    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    r = subprocess.run(orden, cwd=BACKEND, capture_output=True, encoding="utf-8", env=entorno, check=True)
    return tokens(SKILL), tokens(CUERPO), tokens(r.stdout)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    definiciones, respuesta_mcp = asyncio.run(medir_mcp())
    descripcion, cuerpo, respuesta_cli = medir_cli()
    print("Tokens aproximados          MCP   Skill y CLI")
    print(f"Siempre en el contexto   {definiciones:>6}   {descripcion:>11}")
    print(f"Al usarlo la primera vez {0:>6}   {cuerpo:>11}")
    print(f"Cada respuesta           {respuesta_mcp:>6}   {respuesta_cli:>11}")
    print(f"\nCon diez servidores como este, {definiciones * 10} tokens antes de escribir nada.")
    print("Si el cliente carga las herramientas bajo demanda, la primera fila baja mucho.")
