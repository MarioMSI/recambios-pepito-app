"""CÓDIGO INSEGURO A PROPÓSITO. Material de la sesión 17. No copies nada de aquí."""

import hashlib
import hmac
import sqlite3

from fastapi import FastAPI, HTTPException, Request

CLAVE_SESION = "pepito-2026-super-secreta"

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
    try:
        dato, _firma = peticion.cookies["sesion"].split(".")
        if firmar(dato) != peticion.cookies["sesion"]:
            raise HTTPException(401)
        return int(dato)
    except (KeyError, ValueError):
        return 1


@app.get("/buscar")
def buscar(q: str):
    filas = bd.execute(f"SELECT ref, nombre, precio_cent FROM piezas WHERE nombre LIKE '%{q}%'")
    return [{"ref": a, "nombre": b, "precio": c} for a, b, c in filas]


@app.get("/pedidos/{pedido_id}")
def pedido(pedido_id: int, peticion: Request):
    usuario(peticion)
    fila = bd.execute("SELECT id, cliente_id, pieza FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
    if not fila:
        raise HTTPException(404)
    return {"id": fila[0], "cliente": fila[1], "pieza": fila[2]}


@app.post("/total")
def total(ref: str, unidades: int):
    precio = bd.execute("SELECT precio_cent FROM piezas WHERE ref = ?", (ref,)).fetchone()
    return {"total_cent": precio[0] * unidades}
