"""Las mismas consultas del servidor MCP desde la terminal.

`uv run python -m pepito.cli piezas "chirría al frenar"`
"""

import argparse
import json

from pepito import consultas


def main() -> None:
    p = argparse.ArgumentParser(prog="pepito", description="Consulta la tienda sin abrir la web")
    orden = p.add_subparsers(dest="orden", required=True)
    b = orden.add_parser("piezas", help="busca por síntoma o nombre")
    b.add_argument("consulta")
    b.add_argument("--coche", default="", help="por ejemplo «Seat Ibiza 1.2 TSI 2015»")
    orden.add_parser("condiciones", help="envíos, garantía, plazos").add_argument("tema")
    a = p.parse_args()
    dato = consultas.piezas(a.consulta, a.coche) if a.orden == "piezas" else consultas.condiciones(a.tema)
    print(json.dumps(dato, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
