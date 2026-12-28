"""Datos de la demo. Las fechas son relativas a hoy, así la demo no caduca."""

import json
from datetime import timedelta
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from pepito.modelos import EstadoPedido, Fragmento, Linea, Pedido, Pieza, Rol, Usuario, ahora
from pepito.rag.vectores import Vectorizador

AQUI = Path(__file__).parent / "catalogo"
MARCAS = (
    "Varta",
    "Brembo",
    "Ferodo",
    "Bosch",
    "Mann",
    "Castrol",
    "Mobil",
    "NGK",
    "Philips",
    "Osram",
    "Monroe",
    "Gates",
)
ELECTRICAS = {"Baterías", "Encendido"}
CAMPOS = {
    "precio": "Precio",
    "stock": "Stock",
    "garantia": "Garantía",
    "start_stop": "Start-Stop",
    "compatible": "Compatible con",
    "homologada": "Homologación",
}


def centimos(texto: str) -> int:
    return round(float(texto.replace("€", "").replace(".", "").replace(",", ".").strip()) * 100)


def sembrar(s: Session, vectorizar: Vectorizador) -> bool:
    """Rellena una base vacía. Devuelve False si ya tenía datos."""
    if s.scalar(select(Usuario).limit(1)):
        return False
    fichas = json.loads((AQUI / "fichas.json").read_text("utf-8"))["fichas"]
    politicas = json.loads((AQUI / "politicas.json").read_text("utf-8"))["politicas"]
    piezas: dict[str, Pieza] = {}
    trozos: list[Fragmento] = []
    for f in fichas:
        hechos = f["hechos"]
        # Precio y stock no van al texto del RAG. Cambian a diario y se leen de la base de datos.
        fijos = ". ".join(f"{CAMPOS[k]}: {v}" for k, v in hechos.items() if k not in ("precio", "stock"))
        trozos.append(
            Fragmento(
                id=f["id"],
                fuente=f["fuente"],
                titulo=f"{f['ref']} · {f['nombre']}",
                texto=f"{f['texto']} {fijos}".strip(),
                ref=f["ref"],
                vigente=f["vigente"],
                fecha=f["fecha"],
            )
        )
        if f["vigente"] and f["fuente"] == "catálogo" and f["ref"] not in piezas and "stock" in hechos:
            piezas[f["ref"]] = Pieza(
                ref=f["ref"],
                nombre=f["nombre"],
                categoria=f["categoria"],
                descripcion=f["texto"],
                marca=next((m for m in MARCAS if m in f["nombre"]), "Pepito"),
                precio_cent=centimos(hechos["precio"]),
                stock=int(hechos["stock"].split()[0]),
                electrica=f["categoria"] in ELECTRICAS or "LED" in f["nombre"],
                datos={k: v for k, v in hechos.items() if k not in ("precio", "stock")},
            )
    piezas["AM-810"].precio_cent = 5900  # El catálogo decía 54 €. La tarifa vigente del distribuidor manda.
    trozos += [
        Fragmento(
            id=p["id"], fuente="política de la tienda", titulo=p["titulo"], texto=p["texto"], fecha="2026-10"
        )
        for p in politicas
    ]
    for t, v in zip(trozos, vectorizar([f"{t.titulo}. {t.texto}" for t in trozos]), strict=True):
        t.vector = v
    ana = Usuario(nombre="Ana", email="ana@pepito.example", coche="Seat Ibiza 1.2 TSI 2015")
    luis = Usuario(nombre="Luis", email="luis@pepito.example", coche="Seat León 1.4 TSI 2017")
    pepito = Usuario(nombre="Pepito", email="mostrador@pepito.example", rol=Rol.EMPLEADO)
    s.add_all([ana, luis, pepito, *piezas.values(), *trozos])
    s.flush()
    hoy = ahora()

    def pedido(id_: str, quien: Usuario, estado: EstadoPedido, dias: int, *refs: str) -> Pedido:
        return Pedido(
            id=id_,
            usuario=quien,
            estado=estado,
            creado=hoy - timedelta(days=dias + 2),
            entregado=hoy - timedelta(days=dias) if estado is EstadoPedido.ENTREGADO else None,
            lineas=[Linea(pieza=piezas[r], unidades=1, precio_cent=piezas[r].precio_cent) for r in refs],
        )

    s.add_all(
        [
            pedido("PP-0987", ana, EstadoPedido.ENTREGADO, 40, "FA-310"),
            pedido("PP-1001", ana, EstadoPedido.ENTREGADO, 3, "PF-102", "LF-050"),
            pedido("PP-1002", luis, EstadoPedido.PREPARANDO, 0, "BT-700"),
            pedido("PP-1003", ana, EstadoPedido.ENTREGADO, 5, "BT-550"),
            pedido("PP-1004", luis, EstadoPedido.ENTREGADO, 2, "DF-115"),
        ]
    )
    return True
