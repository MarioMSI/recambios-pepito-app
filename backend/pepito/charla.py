"""Un turno de conversación de principio a fin. Lanza el grafo, emite eventos y guarda la traza."""

import json
import logging
import sqlite3
import threading
import time
import uuid
from collections import defaultdict
from collections.abc import Iterator
from functools import lru_cache, partial
from typing import Any

from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command
from sqlalchemy import select
from sqlalchemy.orm import Session

from pepito import flags
from pepito.agente.grafo import Entorno, montar
from pepito.agente.herramientas import euros
from pepito.config import RAIZ, ajustes
from pepito.db import sesion
from pepito.llm.aula import CerebroAula
from pepito.llm.proveedores import CerebroRemoto
from pepito.llm.puerto import Cerebro
from pepito.modelos import Devolucion, EstadoDevolucion, Pieza, Turno, Usuario, ahora
from pepito.observabilidad.averias import con_averias, frenar
from pepito.observabilidad.registro import apuntar
from pepito.rag.vectores import VectoresLocales, VectoresOpenAI, Vectorizador
from pepito.seguridad.guardarrailes import tapar_tarjetas

NODOS = ["revisar_entrada", "decidir", "permiso", "ejecutar", "redactar", "revisar_salida"]


class Ocupada(Exception):
    """Ya hay un turno en marcha en esta conversación."""


@lru_cache
def vectorizador() -> Vectorizador:
    a = ajustes()
    # Los vectores se guardan en la base de datos. Cambiar de vectorizador obliga a volver a sembrar.
    return (
        VectoresOpenAI(a.openai_api_key)
        if a.proveedor == "openai" and a.openai_api_key
        else VectoresLocales()
    )


def crear_cerebro(proveedor: str) -> Cerebro:
    a = ajustes()
    clave = {"openai": a.openai_api_key, "anthropic": a.anthropic_api_key}.get(proveedor)
    return CerebroRemoto(proveedor, clave) if clave else CerebroAula()


@lru_cache
def _guardado() -> BaseCheckpointSaver:
    a = ajustes()
    if a.es_postgres:
        from langgraph.checkpoint.postgres import PostgresSaver
        from psycopg.rows import dict_row
        from psycopg_pool import ConnectionPool

        url = a.base_datos.replace("postgresql+psycopg", "postgresql", 1)
        opciones = {"autocommit": True, "prepare_threshold": 0, "row_factory": dict_row}
        guardado: Any = PostgresSaver(ConnectionPool(url, kwargs=opciones, open=True))
    else:
        ruta = ":memory:" if ":memory:" in a.base_datos else RAIZ / "datos" / "charlas.db"
        guardado = SqliteSaver(sqlite3.connect(ruta, check_same_thread=False))
    guardado.setup()
    return guardado


@lru_cache
def grafo():
    return montar(_guardado())


def _conf(hilo: str) -> RunnableConfig:
    return {"configurable": {"thread_id": hilo}}


def hilo_de(s: Session, u: Usuario, *, nuevo: bool = False) -> str:
    if nuevo or not u.hilo:
        u.hilo = f"{u.id}-{uuid.uuid4().hex[:12]}"
        s.flush()
    return u.hilo


def pendiente(s: Session, hilo: str) -> dict[str, Any] | None:
    """Lo que está esperando el sí del cliente."""
    parado = grafo().get_state(_conf(hilo)).interrupts
    if not parado:
        return None
    datos = parado[0].value["datos"]
    p = s.get(Pieza, datos["ref"])
    return datos | {"pieza": p.nombre if p else datos["ref"], "importe": euros(p.precio_cent) if p else ""}


def leer(s: Session, u: Usuario) -> dict[str, Any]:
    """La conversación, con las respuestas del mostrador en su sitio.

    Los avisos se leen de las devoluciones y no se escriben en el grafo. Así el mostrador puede contestar
    mientras el cliente sigue hablando y no hay dos procesos tocando el mismo hilo.
    """
    if not u.hilo:
        return {"mensajes": [], "pendiente": None, "espera_mostrador": False}
    mensajes = list(grafo().get_state(_conf(u.hilo)).values.get("mensajes", []))
    suyas = list(s.scalars(select(Devolucion).where(Devolucion.hilo == u.hilo)))
    for d in suyas:
        if d.resuelta:
            si = d.estado is EstadoDevolucion.APROBADA
            texto = (
                f"He {'aprobado' if si else 'rechazado'} la devolución DEV-{d.id}, {d.linea.pieza.nombre}."
            )
            mensajes.append(
                {
                    "rol": "mostrador",
                    "texto": f"{texto} {d.nota}" if d.nota else texto,
                    "momento": d.resuelta.isoformat(),
                    "aprobada": si,
                }
            )
    mensajes.sort(key=lambda m: m["momento"])
    return {
        "mensajes": mensajes,
        "pendiente": pendiente(s, u.hilo),
        "espera_mostrador": any(d.estado is EstadoDevolucion.PENDIENTE for d in suyas),
    }


_en_marcha: dict[str, threading.Lock] = defaultdict(threading.Lock)


def hablar(usuario_id: int, hilo: str, entrada: str | bool) -> Iterator[str]:
    """Eventos SSE de un turno. `entrada` es un mensaje, o el sí o no a lo que estaba pendiente."""
    cerrojo = _en_marcha[hilo]
    if not cerrojo.acquire(blocking=False):
        raise Ocupada
    try:
        with sesion() as s:
            estado = flags.leer(s)
        proveedor = ajustes().proveedor
        cerebro = crear_cerebro(proveedor)
        entorno = Entorno(
            usuario_id=usuario_id,
            hilo=hilo,
            cerebro=con_averias(cerebro, estado),
            vectorizar=vectorizador(),
            abrir=sesion,
            defensas=estado["defensas"],
            devoluciones=estado["devoluciones"],
            coste_maximo=ajustes().coste_maximo_turno_usd,
            antes_de_ejecutar=partial(frenar, estado),
        )
        yield from _turno(entorno, cerebro.proveedor, entrada)
    finally:
        cerrojo.release()


def _sse(dato: dict[str, Any]) -> str:
    return f"data: {json.dumps(dato, ensure_ascii=False, default=str)}\n\n"


def _turno(x: Entorno, proveedor: str, entrada: str | bool) -> Iterator[str]:
    turno, inicio, pasos, error = uuid.uuid4().hex, time.perf_counter(), [], None
    dato: Any = Command(resume=entrada) if isinstance(entrada, bool) else {"mensaje": entrada}
    yield _sse({"tipo": "inicio", "turno": turno})
    try:
        for e in grafo().stream(dato, _conf(x.hilo), context=x, stream_mode="custom"):
            if e["tipo"] == "paso" and e["estado"] == "sale":
                pasos.append({"nodo": e["nodo"], "ms": e["ms"], "detalle": e["detalle"]})
            yield _sse(e)
        with sesion() as s:
            if espera := pendiente(s, x.hilo):
                yield _sse({"tipo": "confirmar", "datos": espera})
    except Exception as fallo:
        error = type(fallo).__name__
        apuntar("turno.error", nivel=logging.ERROR, turno=turno, error=error, motivo=str(fallo)[:200])
        yield _sse({"tipo": "error", "texto": "Algo ha fallado por nuestra parte. Prueba otra vez."})
    ms = round((time.perf_counter() - inicio) * 1000)
    usos = [p["detalle"]["uso"] for p in pasos if p["detalle"].get("uso")]
    coste, tokens = sum(u["usd"] for u in usos), sum(u["entrada"] + u["salida"] for u in usos)
    texto = tapar_tarjetas(entrada)[0] if isinstance(entrada, str) else ("Sí" if entrada else "No")
    motivo = _atencion(pasos, error, x.hilo)
    with sesion() as s:
        s.add(
            Turno(
                id=turno,
                hilo=x.hilo,
                usuario_id=x.usuario_id,
                momento=ahora(),
                mensaje=texto[:300],
                proveedor=proveedor,
                ms=ms,
                tokens=tokens,
                coste_usd=coste,
                atencion=motivo,
                pasos=pasos,
            )
        )
    apuntar(
        "turno", turno=turno, hilo=x.hilo, proveedor=proveedor, ms=ms, coste_usd=coste, tokens=tokens,
        pasos=[p["nodo"] for p in pasos], atencion=motivo,
    )  # fmt: skip
    yield _sse({"tipo": "fin", "turno": turno, "ms": ms, "coste_usd": coste, "tokens": tokens})


def _atencion(pasos: list[dict[str, Any]], error: str | None, hilo: str) -> str | None:
    d = {p["nodo"]: p["detalle"] for p in pasos}
    if error:
        return f"El turno ha fallado, {error}"
    if d.get("revisar_entrada", {}).get("inyeccion"):
        return "Ha intentado dar órdenes al asistente"
    if d.get("revisar_salida", {}).get("fallos"):
        return "Se ha retenido una respuesta con datos sin comprobar"
    if d.get("ejecutar", {}).get("accion") == "buscar_piezas" and not d["ejecutar"]["usados"]:
        return "No ha encontrado ninguna pieza"
    return None
