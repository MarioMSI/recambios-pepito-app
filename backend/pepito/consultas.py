"""Consultas de solo lectura que comparten el servidor MCP y la línea de comandos."""

from pepito.agente.herramientas import euros
from pepito.catalogo.coches import leer_coche
from pepito.charla import vectorizador
from pepito.db import crear_tablas, sesion
from pepito.modelos import Pieza
from pepito.rag.buscador import buscar
from pepito.semilla import sembrar


def preparar() -> None:
    crear_tablas()
    with sesion() as s:
        sembrar(s, vectorizador())


def piezas(consulta: str, coche: str = "") -> list[dict]:
    preparar()
    with sesion() as s:
        r = buscar(s, consulta, vectorizador(), coche=leer_coche(coche))
        halladas = [p for h in r.usados if h.ref and (p := s.get(Pieza, h.ref))]
        return [
            {"ref": p.ref, "nombre": p.nombre, "precio": euros(p.precio_cent), "stock": p.stock}
            for p in halladas
        ]


def condiciones(tema: str) -> list[str]:
    preparar()
    with sesion() as s:
        return [h.texto for h in buscar(s, tema, vectorizador(), cuantos=2, politicas=True).usados]
