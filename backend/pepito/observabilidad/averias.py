"""Averías a propósito para la sesión 19. Se ve el síntoma y el agente busca la causa en las trazas."""

import time
from collections.abc import Iterator

from pepito.llm.puerto import Cerebro, Contexto, Decision, Uso


class ModeloCaido:
    """Se comporta como una API que no contesta. El grafo tiene que pasar al respaldo."""

    proveedor = "caido"

    def __init__(self) -> None:
        self.ultimo_uso = Uso(modelo="caido")

    def decidir(self, c: Contexto) -> Decision:
        raise TimeoutError("El proveedor no ha contestado a tiempo")

    def redactar(self, c: Contexto) -> Iterator[str]:
        raise TimeoutError("El proveedor no ha contestado a tiempo")


class ModeloConfuso(ModeloCaido):
    """Propone una llamada con un pedido que no tiene el formato correcto."""

    proveedor = "confuso"

    def decidir(self, c: Contexto) -> Decision:
        return Decision(accion="consultar_pedidos", razon="Quiero ver el pedido", pedido="el de ayer")


def con_averias(cerebro: Cerebro, flags: dict[str, bool]) -> Cerebro:
    if flags["averia_modelo"]:
        return ModeloCaido()
    return ModeloConfuso() if flags["averia_decision"] else cerebro


def frenar(flags: dict[str, bool]) -> None:
    if flags["averia_lenta"]:
        time.sleep(2)
