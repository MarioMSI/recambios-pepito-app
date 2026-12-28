"""Vectores. Con clave de OpenAI se usan los suyos. Sin clave, unos locales que solo comparan escritura."""

import hashlib
import math
from collections.abc import Sequence
from typing import Protocol

from pydantic import SecretStr

from pepito.catalogo.coches import llano
from pepito.modelos import DIMENSIONES


class Vectorizador(Protocol):
    nombre: str

    def __call__(self, textos: Sequence[str]) -> list[list[float]]: ...


class VectoresLocales:
    """Trozos de tres letras repartidos en 256 casillas. No entiende sinónimos, y se dice en la interfaz."""

    nombre = "local"

    def __call__(self, textos: Sequence[str]) -> list[list[float]]:
        return [self._uno(t) for t in textos]

    @staticmethod
    def _uno(texto: str) -> list[float]:
        v = [0.0] * DIMENSIONES
        for palabra in llano(texto).split():
            marcada = f"#{palabra}#"
            for i in range(max(1, len(marcada) - 2)):
                h = int.from_bytes(hashlib.blake2b(marcada[i : i + 3].encode(), digest_size=4).digest())
                v[h % DIMENSIONES] += 1.0 if h & 0x80000000 else -1.0
        norma = math.sqrt(sum(x * x for x in v)) or 1.0
        return [round(x / norma, 5) for x in v]


class VectoresOpenAI:
    nombre = "text-embedding-3-small"

    def __init__(self, clave: SecretStr) -> None:
        from langchain_openai import OpenAIEmbeddings

        self._modelo = OpenAIEmbeddings(model=self.nombre, dimensions=DIMENSIONES, openai_api_key=clave)

    def __call__(self, textos: Sequence[str]) -> list[list[float]]:
        return self._modelo.embed_documents(list(textos))


def coseno(a: Sequence[float], b: Sequence[float]) -> float:
    producto = sum(x * y for x, y in zip(a, b, strict=True))
    return producto / ((math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))) or 1.0)
