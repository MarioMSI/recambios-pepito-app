"""Lo que el agente puede hacer. El usuario llega siempre de la sesión, nunca del texto."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from pepito.catalogo.coches import es_compatible, leer_coche
from pepito.devoluciones.servicio import NoDisponible, solicitar
from pepito.llm.puerto import Decision
from pepito.modelos import Pedido, Pieza, Usuario
from pepito.rag.buscador import buscar
from pepito.rag.vectores import Vectorizador


def euros(cent: int) -> str:
    return f"{cent // 100},{cent % 100:02d} €"


def buscar_piezas(s: Session, u: Usuario, d: Decision, vec: Vectorizador) -> dict:
    coche = leer_coche(d.coche or "") or leer_coche(d.consulta or "") or leer_coche(u.coche or "")
    r = buscar(s, d.consulta or "", vec, coche=coche)
    piezas, vistas = [], set()
    for h in r.usados:
        p = s.get(Pieza, h.ref) if h.ref else None
        if not p or p.ref in vistas:
            continue
        vistas.add(p.ref)
        piezas.append(
            {
                "ref": p.ref,
                "nombre": p.nombre,
                "categoria": p.categoria,
                "precio": euros(p.precio_cent),
                "stock": p.stock,
                "compatible": es_compatible(p.datos.get("compatible", ""), coche) if coche else None,
                "ficha": h.texto,
                "fuente": f"{h.fuente}, {h.fecha}",
            }
        )
    return {
        "accion": "buscar_piezas",
        "coche": str(coche) if coche else None,
        "piezas": piezas,
        "usados": [{"id": h.id, "titulo": h.titulo, "nota": h.nota, "fuente": h.fuente} for h in r.usados],
        "descartados": [{"id": h.id, "titulo": h.titulo, "motivo": m} for h, m in r.descartados],
    }


def consultar_politica(s: Session, d: Decision, vec: Vectorizador) -> dict:
    r = buscar(s, d.consulta or "", vec, cuantos=2, politicas=True)
    return {
        "accion": "consultar_politica",
        "textos": [{"titulo": h.titulo, "texto": h.texto} for h in r.usados],
        "usados": [{"id": h.id, "titulo": h.titulo, "nota": h.nota, "fuente": h.fuente} for h in r.usados],
        "descartados": [],
    }


def consultar_pedidos(s: Session, u: Usuario, d: Decision) -> dict:
    q = select(Pedido).where(Pedido.usuario_id == u.id).order_by(Pedido.creado.desc())
    if d.pedido:
        q = q.where(Pedido.id == d.pedido)
    return {
        "accion": "consultar_pedidos",
        "pedidos": [
            {
                "id": p.id,
                "estado": p.estado.value,
                "entregado": p.entregado.date().isoformat() if p.entregado else None,
                "total": euros(p.total_cent),
                "lineas": [
                    {
                        "ref": x.pieza_ref,
                        "nombre": x.pieza.nombre,
                        "devolucion": x.devolucion.estado.value if x.devolucion else None,
                    }
                    for x in p.lineas
                ],
            }
            for p in s.scalars(q)
        ],
    }


def solicitar_devolucion(s: Session, u: Usuario, d: Decision, hilo: str) -> dict:
    base = {"accion": "solicitar_devolucion", "pedido": d.pedido, "ref": d.ref}
    try:
        dev, dictamen = solicitar(
            s,
            u,
            d.pedido or "",
            d.ref or "",
            motivo=d.motivo or "Sin motivo",
            montada=bool(d.montada),
            embalaje_original=bool(d.embalaje_original),
            hilo=hilo,
        )
    except NoDisponible as e:
        return base | {"resultado": "no_disponible", "resumen": str(e)}
    if dev is None:
        return base | {
            "resultado": "rechazada",
            "codigo": dictamen.codigo,
            "resumen": f"No se puede solicitar. {dictamen.motivo}",
        }
    return base | {
        "resultado": "pendiente",
        "codigo": dictamen.codigo,
        "devolucion": dev.id,
        "resumen": (
            f"Solicitud DEV-{dev.id} registrada. Ahora la revisa una persona del mostrador "
            "y te aviso aquí mismo en cuanto conteste."
        ),
    }
