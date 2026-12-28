"""El laboratorio con los seis fallos corregidos. Cada arreglo dice por qué."""

import hashlib
import hmac
import os
import sqlite3
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query, Request

# Sale del entorno y sin ella no arranca. Un valor por defecto sería otra clave en el código.
CLAVE_SESION = os.environ["LAB_CLAVE_SESION"]

bd = sqlite3.connect(":memory:", check_same_thread=False)
bd.executescript("""
CREATE TABLE piezas (ref TEXT, nombre TEXT, precio_cent INTEGER);
CREATE TABLE clientes (id INTEGER, nombre TEXT, email TEXT);
CREATE TABLE pedidos (id INTEGER, cliente_id INTEGER, pieza TEXT);
INSERT INTO piezas VALUES ('BT-550', 'Batería Varta EFB 60 Ah', 11900), ('PF-102', 'Pastillas Ferodo', 2990);
INSERT INTO clientes VALUES (1, 'Ana', 'ana@pepito.example'), (2, 'Luis', 'luis@pepito.example');
INSERT INTO pedidos VALUES (1001, 1, 'PF-102'), (1004, 2, 'DF-115');
""")
app = FastAPI()


def firmar(dato: str) -> str:
    return dato + "." + hmac.new(CLAVE_SESION.encode(), dato.encode(), hashlib.sha256).hexdigest()


def usuario(peticion: Request) -> int:
    # Ante la duda se cierra. Una cookie rota no es Ana, es nadie.
    galleta = peticion.cookies.get("sesion", "")
    dato = galleta.partition(".")[0]
    if not dato.isdigit() or not hmac.compare_digest(firmar(dato).encode(), galleta.encode()):
        raise HTTPException(401)
    return int(dato)


@app.get("/buscar")
def buscar(q: Annotated[str, Query(max_length=80)]):
    # El texto viaja como dato y la base de datos no lo puede confundir con una orden.
    filas = bd.execute("SELECT ref, nombre, precio_cent FROM piezas WHERE nombre LIKE ?", (f"%{q}%",))
    return [{"ref": a, "nombre": b, "precio": c} for a, b, c in filas]


@app.get("/pedidos/{pedido_id}")
def pedido(pedido_id: int, peticion: Request):
    # El dueño va en la consulta. Un pedido ajeno y uno inexistente responden lo mismo.
    fila = bd.execute(
        "SELECT id, cliente_id, pieza FROM pedidos WHERE id = ? AND cliente_id = ?",
        (pedido_id, usuario(peticion)),
    ).fetchone()
    if not fila:
        raise HTTPException(404)
    return {"id": fila[0], "cliente": fila[1], "pieza": fila[2]}


@app.post("/total")
def total(ref: str, unidades: Annotated[int, Query(ge=1, le=20)]):
    precio = bd.execute("SELECT precio_cent FROM piezas WHERE ref = ?", (ref,)).fetchone()
    if not precio:
        raise HTTPException(404)
    return {"total_cent": precio[0] * unidades}
