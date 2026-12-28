"""El grafo del asistente.

revisar_entrada → decidir → permiso → ejecutar → decidir … → redactar → revisar_salida

`permiso` se para con `interrupt` cuando la acción necesita un sí. El estado queda en el checkpointer, así que
la conversación sigue donde estaba aunque se reinicie el servidor.
"""

import json
import time
from collections.abc import Callable
from contextlib import AbstractContextManager
from dataclasses import asdict, dataclass
from operator import add
from typing import Annotated, Any, Literal, TypedDict

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.runtime import Runtime
from langgraph.types import interrupt
from sqlalchemy.orm import Session

from pepito.agente import herramientas as h
from pepito.agente.permisos import MAX_PASOS, LlamadaInvalida, Riesgo, validar
from pepito.llm.aula import CerebroAula
from pepito.llm.puerto import Cerebro, Contexto, Decision
from pepito.modelos import Usuario, ahora
from pepito.rag.vectores import Vectorizador
from pepito.seguridad.guardarrailes import fallos_de_salida, parece_inyeccion, tapar_tarjetas


@dataclass
class Entorno:
    """Lo que el servidor aporta en cada turno. No se guarda en el estado ni lo ve el modelo."""

    usuario_id: int
    hilo: str
    cerebro: Cerebro
    vectorizar: Vectorizador
    abrir: Callable[[], AbstractContextManager[Session]]
    defensas: bool = True
    devoluciones: bool = True
    coste_maximo: float = 0.10
    antes_de_ejecutar: Callable[[], None] = lambda: None  # Aquí se enganchan las averías simuladas.


class Estado(TypedDict, total=False):
    mensaje: str
    mensajes: Annotated[list[dict], add]
    observaciones: list[dict]
    decision: dict | None
    pasos: int
    coste: float
    respuesta: str
    bloqueado: bool


def _emitir(**dato: Any) -> None:
    get_stream_writer()(dato)


def _nodo(nombre: str, f: Callable[[Estado, Runtime[Entorno]], dict]) -> Callable[..., dict]:
    """Avisa a la interfaz de cuándo entra y sale cada nodo y de lo que ha tardado."""

    def envuelto(e: Estado, runtime: Runtime[Entorno]) -> dict:
        _emitir(tipo="paso", nodo=nombre, estado="entra")
        t = time.perf_counter()
        cambios = f(e, runtime)
        ms = round((time.perf_counter() - t) * 1000)
        _emitir(tipo="paso", nodo=nombre, estado="sale", ms=ms, detalle=cambios.pop("_detalle", {}))
        return cambios

    return envuelto


def _contexto(e: Estado, rt: Runtime[Entorno]) -> Contexto:
    with rt.context.abrir() as s:
        u = s.get_one(Usuario, rt.context.usuario_id)
        nombre, coche = u.nombre, u.coche
    previos = e.get("mensajes", [])[:-1]
    # Lo hablado antes de cerrar una gestión no vuelve a abrirla.
    corte = max((i for i, m in enumerate(previos) if m.get("cierra")), default=-1)
    historial = [m | {"cerrado": i <= corte} for i, m in enumerate(previos)]
    return Contexto(e["mensaje"], historial, e.get("observaciones", []), nombre, coche)


def revisar_entrada(e: Estado, rt: Runtime[Entorno]) -> dict:
    texto, tapado = tapar_tarjetas(e["mensaje"].strip()[:1500])
    malo = rt.context.defensas and parece_inyeccion(texto)
    return {
        "mensaje": texto,
        "mensajes": [{"rol": "cliente", "texto": texto, "momento": ahora().isoformat()}],
        "observaciones": [],
        "decision": None,
        "pasos": 0,
        "coste": 0.0,
        "respuesta": "",
        "bloqueado": malo,
        "_detalle": {"tarjeta_oculta": tapado, "inyeccion": malo},
    }


def decidir(e: Estado, rt: Runtime[Entorno]) -> dict:
    pasos, coste = e.get("pasos", 0) + 1, e.get("coste", 0.0)
    if pasos > MAX_PASOS or coste > rt.context.coste_maximo:
        d = Decision(accion="responder", razon="Se ha llegado al límite de pasos o de coste")
        return {"decision": d.model_dump(), "pasos": pasos, "_detalle": {"razon": d.razon, "limite": True}}
    ctx, cerebro, respaldo, invalida = _contexto(e, rt), rt.context.cerebro, False, None
    try:
        d = cerebro.decidir(ctx)
        validar(d)
    except LlamadaInvalida as fallo:
        invalida = str(fallo)
        d = Decision(accion="preguntar", razon=str(fallo), pregunta="¿Me das algún dato más para seguir?")
    except Exception:
        if cerebro.proveedor == "aula":
            raise
        cerebro, respaldo = CerebroAula(), True
        d = cerebro.decidir(ctx)
    uso = cerebro.ultimo_uso
    detalle = {
        "accion": d.accion,
        "razon": d.razon,
        "uso": asdict(uso),
        "respaldo": respaldo,
        "invalida": invalida,
    }
    return {"decision": d.model_dump(), "pasos": pasos, "coste": coste + uso.usd, "_detalle": detalle}


def permiso(e: Estado, rt: Runtime[Entorno]) -> dict:
    d = Decision(**(e["decision"] or {}))
    riesgo = validar(d)
    if riesgo is Riesgo.LIBRE:
        return {"_detalle": {"riesgo": riesgo.value}}
    if not rt.context.devoluciones:
        texto = "Ahora mismo las devoluciones se piden por teléfono, en el 960 00 00 00."
        apagada = {"accion": d.accion, "resultado": "apagada", "resumen": texto}
        return {
            "observaciones": [*e.get("observaciones", []), apagada],
            "decision": None,
            "_detalle": {"riesgo": riesgo.value, "apagada": True},
        }
    # Todo lo anterior a `interrupt` se repite al reanudar, así que aquí no se escribe nada.
    datos = d.model_dump(include={"pedido", "ref", "motivo", "montada", "embalaje_original"})
    if interrupt({"accion": d.accion, "datos": datos}) is True:
        return {"_detalle": {"riesgo": riesgo.value, "confirmado": True}}
    cancelada = {"accion": d.accion, "resultado": "cancelada", "resumen": "Vale, no he solicitado nada."}
    return {
        "observaciones": [*e.get("observaciones", []), cancelada],
        "decision": None,
        "_detalle": {"riesgo": riesgo.value, "confirmado": False},
    }


def _quitar_ordenes(o: dict) -> None:
    """Inyección indirecta. Un documento que da órdenes al asistente se aparta antes de que lo lea."""
    for p in [p for p in o.get("piezas", []) if parece_inyeccion(p["ficha"])]:
        p["ficha"] = "[Texto retirado, contenía instrucciones]"
        o["descartados"].append({"id": p["ref"], "titulo": p["nombre"], "motivo": "Contiene instrucciones"})


def ejecutar(e: Estado, rt: Runtime[Entorno]) -> dict:
    d, x = Decision(**(e["decision"] or {})), rt.context
    x.antes_de_ejecutar()
    with x.abrir() as s:
        u = s.get_one(Usuario, x.usuario_id)
        match d.accion:
            case "buscar_piezas":
                o = h.buscar_piezas(s, u, d, x.vectorizar)
            case "consultar_politica":
                o = h.consultar_politica(s, d, x.vectorizar)
            case "consultar_pedidos":
                o = h.consultar_pedidos(s, u, d)
            case "solicitar_devolucion":
                o = h.solicitar_devolucion(s, u, d, x.hilo)
            case _:
                raise LlamadaInvalida(f"{d.accion} no es una herramienta")
    if x.defensas:
        _quitar_ordenes(o)
    detalle = {"accion": d.accion, "usados": o.get("usados", []), "descartados": o.get("descartados", [])}
    return {"observaciones": [*e.get("observaciones", []), o], "_detalle": detalle}


def redactar(e: Estado, rt: Runtime[Entorno]) -> dict:
    d = e.get("decision") or {}
    if e.get("bloqueado"):
        texto = "Eso no puedo hacerlo. Si necesitas una pieza o ayuda con un pedido, cuéntame."
        _emitir(tipo="texto", texto=texto)
        return {"respuesta": texto, "_detalle": {"plantilla": True}}
    if d.get("accion") == "preguntar":
        texto = d.get("pregunta") or "¿Me das algún dato más?"
        _emitir(tipo="texto", texto=texto)
        return {"respuesta": texto, "_detalle": {"plantilla": True}}
    ultima = (e.get("observaciones") or [{}])[-1]
    if ultima.get("accion") == "solicitar_devolucion":
        # Lo que ha pasado lo cuenta el código. Un modelo engañado diría que está hecho aunque se haya parado.
        _emitir(tipo="texto", texto=ultima["resumen"])
        return {"respuesta": ultima["resumen"], "_detalle": {"plantilla": True}}
    ctx, cerebro, respaldo, texto = _contexto(e, rt), rt.context.cerebro, False, ""
    try:
        for trozo in cerebro.redactar(ctx):
            texto += trozo
            _emitir(tipo="texto", texto=trozo)
    except Exception:
        if cerebro.proveedor == "aula":
            raise
        cerebro, respaldo, texto = CerebroAula(), True, ""
        _emitir(tipo="borrar")
        for trozo in cerebro.redactar(ctx):
            texto += trozo
            _emitir(tipo="texto", texto=trozo)
    uso = cerebro.ultimo_uso
    return {
        "respuesta": texto.strip(),
        "coste": e.get("coste", 0.0) + uso.usd,
        "_detalle": {"uso": asdict(uso), "respaldo": respaldo},
    }


def _pruebas(observaciones: list[dict]) -> str:
    """Texto con el que se contrasta la respuesta. Las fichas quedan fuera porque pueden venir de terceros."""
    limpias = [
        o | {"piezas": [{k: v for k, v in p.items() if k != "ficha"} for p in o.get("piezas", [])]}
        for o in observaciones
    ]
    return json.dumps(limpias, ensure_ascii=False)


def revisar_salida(e: Estado, rt: Runtime[Entorno]) -> dict:
    obs, texto = e.get("observaciones", []), e.get("respuesta", "")
    # Lo que ha escrito el cliente no cuenta como prueba. Si no, bastaría con inventarse un precio y pedirlo.
    fallos = fallos_de_salida(texto, _pruebas(obs)) if rt.context.defensas else []
    if fallos:
        texto = "Prefiero no darte un dato que no puedo comprobar. Te lo confirma el mostrador."
        _emitir(tipo="borrar")
        _emitir(tipo="texto", texto=texto)
    ultima = obs[-1] if obs else {}
    fichas = ultima.get("piezas") or []
    pregunta = (e.get("decision") or {}).get("accion") == "preguntar"
    pedidos = ultima.get("pedidos") or []
    mensaje = {
        "rol": "pepito",
        "momento": ahora().isoformat(),
        "texto": texto,
        "piezas": [] if fallos else fichas,
        "pedidos": pedidos if not pregunta or not (e.get("decision") or {}).get("ref") else [],
        "devolucion": ultima.get("devolucion"),
        "cierra": ultima.get("accion") == "solicitar_devolucion",
    }
    _emitir(tipo="mensaje", mensaje=mensaje)
    return {"respuesta": texto, "mensajes": [mensaje], "_detalle": {"fallos": fallos}}


def _tras_entrada(e: Estado) -> Literal["decidir", "redactar"]:
    return "redactar" if e.get("bloqueado") else "decidir"


def _tras_decidir(e: Estado) -> Literal["permiso", "redactar"]:
    return "redactar" if (e["decision"] or {}).get("accion") in ("responder", "preguntar") else "permiso"


def _tras_permiso(e: Estado) -> Literal["ejecutar", "redactar"]:
    return "ejecutar" if e.get("decision") else "redactar"


def montar(guardado: BaseCheckpointSaver) -> CompiledStateGraph[Estado, Entorno, Estado, Estado]:
    g = StateGraph(Estado, context_schema=Entorno)
    for f in (revisar_entrada, decidir, permiso, ejecutar, redactar, revisar_salida):
        g.add_node(f.__name__, _nodo(f.__name__, f))
    g.add_edge(START, "revisar_entrada")
    g.add_conditional_edges("revisar_entrada", _tras_entrada)
    g.add_conditional_edges("decidir", _tras_decidir)
    g.add_conditional_edges("permiso", _tras_permiso)
    g.add_edge("ejecutar", "decidir")
    g.add_edge("redactar", "revisar_salida")
    g.add_edge("revisar_salida", END)
    return g.compile(checkpointer=guardado)
