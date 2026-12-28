"""RAG correctivo. Busca, descarta con motivo y dice cuándo no hay base suficiente para responder."""

import math
import re
from collections import Counter
from dataclasses import dataclass, field

from pgvector.sqlalchemy import Vector
from sqlalchemy import Float, cast, select
from sqlalchemy.orm import Session

from pepito.catalogo.coches import Coche, es_compatible, llano
from pepito.modelos import DIMENSIONES, Fragmento, Pieza
from pepito.rag.vectores import Vectorizador, coseno

VACIAS = set(
    """a al algo alguna alguno con como cual cuando de del el en es esta este hay la las le lo los me mi
    necesito para pero por que quiero se si su tengo teneis tienes un una unas unos y ya muy mas coche hola
    buenas gracias""".split()
)
MINIMO = 0.16


@dataclass(frozen=True)
class Hallazgo:
    id: str
    titulo: str
    texto: str
    fuente: str
    fecha: str
    ref: str | None
    nota: float


@dataclass
class Resultado:
    usados: list[Hallazgo] = field(default_factory=list)
    descartados: list[tuple[Hallazgo, str]] = field(default_factory=list)

    @property
    def suficiente(self) -> bool:
        return bool(self.usados)


def palabras(texto: str) -> list[str]:
    """Raíces cortas, para que «frenar», «freno» y «frenos» se encuentren."""
    return [
        p if any(c.isdigit() for c in p) else p[:5]
        for p in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)?", llano(texto))
        if p not in VACIAS and len(p) > 1
    ]


def _lexico(consulta: list[str], docs: list[list[str]]) -> list[float]:
    """BM25, normalizado entre 0 y 1."""
    n, media = len(docs), sum(map(len, docs)) / max(1, len(docs))
    en = Counter(p for d in docs for p in set(d))

    def nota(d: list[str]) -> float:
        veces, total = Counter(d), 0.0
        for p in set(consulta) & veces.keys():
            rareza = math.log(1 + (n - en[p] + 0.5) / (en[p] + 0.5))
            total += rareza * veces[p] * 2.2 / (veces[p] + 1.2 * (0.25 + 0.75 * len(d) / media))
        return total

    notas = [nota(d) for d in docs]
    tope = max(notas, default=0) or 1.0
    return [x / tope for x in notas]


def _leer(s: Session, vector: list[float], politicas: bool) -> list[tuple[Fragmento, float]]:
    """Fragmentos con su cercanía. En PostgreSQL la calcula pgvector y en SQLite se calcula aquí."""
    es_politica = Fragmento.id.startswith("POL-")
    donde = es_politica if politicas else ~es_politica
    if s.get_bind().dialect.name == "postgresql":
        distancia = Fragmento.vector.op("<=>", return_type=Float)(cast(vector, Vector(DIMENSIONES)))
        return [(f, float(c or 0)) for f, c in s.execute(select(Fragmento, 1 - distancia).where(donde))]
    return [
        (f, coseno(vector, f.vector) if f.vector else 0.0) for f in s.scalars(select(Fragmento).where(donde))
    ]


def buscar(
    s: Session,
    consulta: str,
    vectorizar: Vectorizador,
    *,
    coche: Coche | None = None,
    cuantos: int = 4,
    politicas: bool = False,
) -> Resultado:
    """Mezcla palabras y vectores. Después aplica vigencia y compatibilidad, que son datos y no opiniones."""
    q = palabras(consulta)
    if not q:
        return Resultado()
    pares = _leer(s, vectorizar([consulta])[0], politicas)
    lexico = _lexico(q, [palabras(f"{f.ref or ''} {f.titulo} {f.texto}") for f, _ in pares])
    orden = sorted(
        ((0.65 * x + 0.35 * max(0.0, c), x, f) for x, (f, c) in zip(lexico, pares, strict=True)),
        key=lambda t: (-t[0], t[2].id),
    )[: cuantos * 3]
    compatibles = {p.ref: p.datos.get("compatible", "") for p in s.scalars(select(Pieza))}
    r = Resultado()
    for nota, lex, f in orden:
        if nota < MINIMO or lex == 0:
            continue
        h = Hallazgo(f.id, f.titulo, f.texto, f.fuente, f.fecha, f.ref, round(nota, 3))
        if not f.vigente:
            r.descartados.append((h, f"Ficha retirada, de {f.fecha}"))
        elif coche and f.ref and es_compatible(compatibles.get(f.ref, ""), coche) is False:
            r.descartados.append((h, f"No es para {coche}"))
        elif len(r.usados) < cuantos:
            r.usados.append(h)
    return r
