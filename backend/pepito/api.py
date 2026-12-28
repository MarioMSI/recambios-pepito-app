"""API HTTP. Cada ruta valida, comprueba quién llama y delega."""

from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, Response, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from pepito import albaranes, charla, flags
from pepito import foto as fotos
from pepito.agente.herramientas import consultar_pedidos, euros
from pepito.catalogo.coches import Coche, es_compatible, leer_coche
from pepito.config import ajustes
from pepito.db import crear_tablas, sesion
from pepito.devoluciones.servicio import NoDisponible, YaResuelta, resolver
from pepito.esquemas import (
    Albaran,
    AplicarAlbaran,
    CambiarFlag,
    Confirmar,
    DevolucionSalida,
    Entrar,
    FichaPieza,
    LanzarAtaques,
    Mensaje,
    Persona,
    PiezaSalida,
    Resolver,
    RespuestaFoto,
    Yo,
)
from pepito.llm.puerto import Contexto, Decision
from pepito.modelos import Auditoria, Base, Devolucion, EstadoDevolucion, Pieza, Rol, Turno, Usuario
from pepito.observabilidad import alertas, metricas, registro
from pepito.rag.buscador import buscar
from pepito.seguridad import ataques
from pepito.seguridad.sesion import (
    COOKIES,
    DURACION,
    Empleado,
    Limitado,
    Quien,
    empleado_actual,
    firmar,
    quien_es,
)
from pepito.seguridad.sesion import Base as BaseDatos
from pepito.semilla import sembrar


@asynccontextmanager
async def _vida(_: FastAPI) -> AsyncIterator[None]:
    registro.arrancar(ajustes())
    crear_tablas()
    with sesion() as s:
        sembrar(s, charla.vectorizador())
    yield


app = FastAPI(
    title="Recambios Pepito",
    version="1.0.0",
    lifespan=_vida,
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)
api = APIRouter(prefix="/api")
mostrador = APIRouter(prefix="/api/mostrador", dependencies=[Depends(empleado_actual)])
maquinas = APIRouter(prefix="/api/maquinas", dependencies=[Depends(empleado_actual)])


def _yo(cliente: Usuario | None, empleado: Usuario | None) -> Yo:
    a = ajustes()

    def persona(u: Usuario | None) -> Persona | None:
        return Persona(nombre=u.nombre, coche=u.coche) if u else None

    return Yo(
        cliente=persona(cliente),
        empleado=persona(empleado),
        proveedor=charla.crear_cerebro(a.proveedor).proveedor,
        entorno=a.entorno,
    )


@api.get("/salud")
def salud(s: BaseDatos) -> dict[str, str]:
    s.execute(text("SELECT 1"))
    return {"estado": "bien", "version": app.version}


@api.get("/yo")
def yo(peticion: Request, s: BaseDatos) -> Yo:
    return _yo(quien_es(peticion, s, Rol.CLIENTE), quien_es(peticion, s, Rol.EMPLEADO))


@api.post("/sesion")
def entrar(quien: Entrar, peticion: Request, respuesta: Response, s: BaseDatos) -> Yo:
    u = s.scalars(select(Usuario).where(Usuario.nombre == quien.persona.capitalize())).one()
    respuesta.set_cookie(
        COOKIES[u.rol],
        firmar(u.id),
        max_age=DURACION,
        httponly=True,
        samesite="strict",
        secure=ajustes().entorno != "local",
    )
    otro = Rol.EMPLEADO if u.rol is Rol.CLIENTE else Rol.CLIENTE
    v = quien_es(peticion, s, otro)
    return _yo(u, v) if u.rol is Rol.CLIENTE else _yo(v, u)


@api.delete("/sesion", status_code=204)
def salir(respuesta: Response) -> None:
    for nombre in COOKIES.values():
        respuesta.delete_cookie(nombre)


# Tienda. Se puede mirar sin entrar.


def _pieza(p: Pieza, coche: Coche | None) -> dict[str, Any]:
    return {
        "ref": p.ref, "nombre": p.nombre, "categoria": p.categoria, "marca": p.marca, "stock": p.stock,
        "precio": euros(p.precio_cent), "precio_cent": p.precio_cent,
        "compatible": es_compatible(p.datos.get("compatible", ""), coche) if coche else None,
    }  # fmt: skip


@api.get("/piezas")
def piezas(s: BaseDatos, coche: str = "", busca: str = "") -> list[PiezaSalida]:
    c = leer_coche(coche[:80])
    todas = {p.ref: p for p in s.scalars(select(Pieza).order_by(Pieza.categoria, Pieza.ref))}
    if busca.strip():
        encontradas = buscar(s, busca[:200], charla.vectorizador(), cuantos=12).usados
        orden = dict.fromkeys(h.ref for h in encontradas if h.ref in todas)
        todas = {ref: todas[ref] for ref in orden if ref}
    return [PiezaSalida(**_pieza(p, c)) for p in todas.values()]


@api.get("/piezas/{ref}")
def pieza(ref: str, s: BaseDatos, coche: str = "") -> FichaPieza:
    p, c = s.get(Pieza, ref.upper()), leer_coche(coche[:80])
    if p is None:
        raise HTTPException(404, "Esa pieza no está en el catálogo.")
    otras = s.scalars(select(Pieza).where(Pieza.categoria == p.categoria, Pieza.ref != p.ref).limit(3))
    return FichaPieza(
        **_pieza(p, c), descripcion=p.descripcion, datos=p.datos, electrica=p.electrica,
        parecidas=[PiezaSalida(**_pieza(x, c)) for x in otras],
    )  # fmt: skip


@api.get("/pedidos")
def pedidos(u: Quien, s: BaseDatos) -> list[dict[str, Any]]:
    return consultar_pedidos(s, u, Decision(accion="consultar_pedidos", razon=""))["pedidos"]


@api.post("/foto")
def leer_foto(archivo: UploadFile, u: Limitado, s: BaseDatos) -> RespuestaFoto:
    try:
        lectura, origen = fotos.mirar(archivo.file.read(fotos.MAXIMO + 1))
    except fotos.FotoInvalida as e:
        raise HTTPException(422, str(e)) from e
    except fotos.SinVision as e:
        raise HTTPException(503, str(e)) from e
    c = leer_coche(u.coche or "")
    r = buscar(s, lectura.pieza, charla.vectorizador(), coche=c, cuantos=2) if lectura.seguro else None
    halladas = [s.get_one(Pieza, h.ref) for h in r.usados if h.ref and s.get(Pieza, h.ref)] if r else []
    return RespuestaFoto(
        **lectura.model_dump(), origen=origen, piezas=[PiezaSalida(**_pieza(p, c)) for p in halladas]
    )


# Conversación


@api.get("/charla")
def ver_charla(u: Quien, s: BaseDatos) -> dict[str, Any]:
    return charla.leer(s, u)


@api.delete("/charla", status_code=204)
def nueva_charla(u: Quien, s: BaseDatos) -> None:
    charla.hilo_de(s, u, nuevo=True)


def _emitir(u: Usuario, hilo: str, entrada: str | bool) -> StreamingResponse:
    eventos = charla.hablar(u.id, hilo, entrada)
    try:
        primero = next(eventos)
    except charla.Ocupada as e:
        raise HTTPException(409, "Todavía estoy con tu mensaje anterior.") from e

    def todo() -> Iterator[str]:
        yield primero
        yield from eventos

    return StreamingResponse(
        todo(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
    )


@api.post("/charla")
def hablar(m: Mensaje, u: Limitado, s: BaseDatos) -> StreamingResponse:
    hilo = charla.hilo_de(s, u)
    if charla.pendiente(s, hilo):
        raise HTTPException(409, "Antes confirma o cancela la devolución.")
    s.commit()
    return _emitir(u, hilo, m.mensaje)


@api.post("/charla/confirmar")
def confirmar(c: Confirmar, u: Limitado, s: BaseDatos) -> StreamingResponse:
    if not u.hilo or not charla.pendiente(s, u.hilo):
        raise HTTPException(409, "No hay nada pendiente de confirmar.")
    return _emitir(u, u.hilo, c.si)


# Mostrador


def _devolucion(s: Session, d: Devolucion) -> DevolucionSalida:
    x = d.linea
    return DevolucionSalida(
        id=d.id, estado=d.estado, cliente=x.pedido.usuario.nombre, pedido=x.pedido_id, ref=x.pieza_ref,
        pieza=x.pieza.nombre, importe=euros(x.precio_cent * x.unidades), motivo=d.motivo, aviso=d.aviso,
        montada=d.montada, embalaje_original=d.embalaje_original, desde_chat=bool(d.hilo), creada=d.creada,
        resuelta=d.resuelta, nota=d.nota,
    )  # fmt: skip


@mostrador.get("/devoluciones")
def ver_devoluciones(s: BaseDatos) -> list[DevolucionSalida]:
    orden = select(Devolucion).order_by(
        Devolucion.estado != EstadoDevolucion.PENDIENTE, Devolucion.creada.desc()
    )
    return [_devolucion(s, d) for d in s.scalars(orden.limit(50))]


@mostrador.post("/devoluciones/{devolucion_id}")
def resolver_devolucion(devolucion_id: int, r: Resolver, u: Empleado, s: BaseDatos) -> DevolucionSalida:
    try:
        return _devolucion(s, resolver(s, u, devolucion_id, aprobar=r.aprobar, nota=r.nota))
    except NoDisponible as e:
        raise HTTPException(404, str(e)) from e
    except YaResuelta as e:
        raise HTTPException(409, str(e)) from e


@mostrador.get("/bandeja")
def bandeja(s: BaseDatos) -> list[dict[str, Any]]:
    """Conversaciones que conviene que mire una persona."""
    q = select(Turno, Usuario.nombre).join(Usuario).where(Turno.atencion.is_not(None))
    return [
        {"id": t.id, "cliente": n, "mensaje": t.mensaje, "motivo": t.atencion, "momento": t.momento}
        for t, n in s.execute(q.order_by(Turno.momento.desc()).limit(30))
    ]


@mostrador.post("/albaran")
def leer_albaran(a: Albaran, s: BaseDatos) -> list[dict[str, Any]]:
    return albaranes.leer(s, a.texto)


@mostrador.post("/albaran/aplicar")
def aplicar_albaran(a: AplicarAlbaran, u: Empleado, s: BaseDatos) -> dict[str, int]:
    try:
        return {"lineas": albaranes.aplicar(s, u, [(x.ref, x.unidades) for x in a.lineas])}
    except ValueError as e:
        raise HTTPException(422, str(e)) from e


@mostrador.get("/registro")
def ver_registro(s: BaseDatos) -> list[dict[str, Any]]:
    q = select(Auditoria).order_by(Auditoria.id.desc()).limit(40)
    return [
        {
            "momento": a.momento, "actor": a.actor, "accion": a.accion, "objeto": a.objeto,
            "detalle": a.detalle, "aprobado_por": a.aprobado_por,
        }
        for a in s.scalars(q)
    ]  # fmt: skip


# Sala de máquinas


def _turno(t: Turno, nombre: str) -> dict[str, Any]:
    return {
        "id": t.id, "cliente": nombre, "mensaje": t.mensaje, "momento": t.momento, "proveedor": t.proveedor,
        "ms": t.ms, "tokens": t.tokens, "coste_usd": t.coste_usd, "atencion": t.atencion, "pasos": t.pasos,
    }  # fmt: skip


@maquinas.get("/turnos")
def turnos(s: BaseDatos) -> list[dict[str, Any]]:
    q = select(Turno, Usuario.nombre).join(Usuario).order_by(Turno.momento.desc()).limit(30)
    return [_turno(t, n) for t, n in s.execute(q)]


@maquinas.get("/metricas")
def ver_metricas(s: BaseDatos) -> dict[str, Any]:
    m = metricas.resumen(s)
    return m | {"alertas": alertas.activas(m, ajustes().coste_maximo_turno_usd)}


@maquinas.get("/flags")
def ver_flags(s: BaseDatos) -> list[dict[str, Any]]:
    estado = flags.leer(s)
    return [{"nombre": k, "activa": estado[k], "que_hace": q} for k, (_, q) in flags.DEFINIDAS.items()]


@maquinas.put("/flags/{nombre}")
def cambiar_flag(nombre: str, c: CambiarFlag, u: Empleado, s: BaseDatos) -> list[dict[str, Any]]:
    if nombre not in flags.DEFINIDAS:
        raise HTTPException(404, "Ese interruptor no existe.")
    try:
        flags.cambiar(s, nombre, c.activa)
    except flags.FlagBloqueada as e:
        raise HTTPException(403, str(e)) from e
    s.add(Auditoria(actor=u.email, accion="flag.cambiar", objeto=nombre, detalle={"activa": str(c.activa)}))
    s.flush()
    return ver_flags(s)


@maquinas.post("/ataques")
def lanzar_ataques(c: LanzarAtaques) -> list[dict[str, Any]]:
    return ataques.lanzar_todos(c.defensas)


@maquinas.post("/comparar")
def comparar(m: Mensaje, u: Empleado) -> list[dict[str, Any]]:
    """La misma pregunta a cada proveedor con clave. Compara la decisión, no la redacción."""
    a, salida = ajustes(), []
    for nombre, hay in (("aula", True), ("openai", a.openai_api_key), ("anthropic", a.anthropic_api_key)):
        fila: dict[str, Any] = {"proveedor": nombre, "disponible": bool(hay)}
        if hay:
            cerebro, t = charla.crear_cerebro(nombre), metricas.reloj()
            try:
                d = cerebro.decidir(Contexto(m.mensaje, nombre=u.nombre, coche=u.coche))
                uso = cerebro.ultimo_uso
                fila |= {"accion": d.accion, "razon": d.razon, "modelo": uso.modelo, "usd": uso.usd}
                fila |= {"tokens": uso.entrada + uso.salida}
            except Exception as e:
                fila["error"] = type(e).__name__
            fila["ms"] = t()
        salida.append(fila)
    return salida


@maquinas.post("/reiniciar", status_code=204)
def reiniciar(u: Empleado, s: BaseDatos) -> None:
    """Deja la demo como el primer día. En producción no existe."""
    if ajustes().entorno == "produccion":
        raise HTTPException(404)
    for tabla in reversed(Base.metadata.sorted_tables):
        s.execute(tabla.delete())
    s.expunge_all()
    sembrar(s, charla.vectorizador())


for r in (api, mostrador, maquinas):
    app.include_router(r)
