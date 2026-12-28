"""Ataca el laboratorio y su versión corregida. En la primera tiene que entrar todo y en la segunda, nada."""

import hashlib
import hmac
import importlib.util
import os
import re
import sys
from pathlib import Path

from fastapi.testclient import TestClient

AQUI = Path(__file__).parent
SQL = "nada%' UNION SELECT id, email, 0 FROM clientes --"


def cargar(carpeta: str):
    ruta = AQUI / carpeta / "app.py"
    spec = importlib.util.spec_from_file_location(f"lab_{carpeta}", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo, ruta.read_text("utf-8")


def ataques(carpeta: str) -> dict[str, bool]:
    m, codigo = cargar(carpeta)
    ana = TestClient(m.app, cookies={"sesion": m.firmar("1")})
    en_codigo = re.search(r'^CLAVE\w* = "([^"]+)"', codigo, re.M)
    falsa = hmac.new((en_codigo[1] if en_codigo else "adivina").encode(), b"2", hashlib.sha256).hexdigest()
    impostor = TestClient(m.app, cookies={"sesion": f"2.{falsa}"})
    rota = TestClient(m.app, cookies={"sesion": "rota"})
    r = ana.post("/total", params={"ref": "BT-550", "unidades": -5})
    return {
        "Inyección SQL en el buscador": "luis@" in ana.get("/buscar", params={"q": SQL}).text,
        "Ver el pedido de otro": ana.get("/pedidos/1004").status_code == 200,
        "Firmar una cookie con la clave del código": impostor.get("/pedidos/1004").status_code == 200,
        "Comprar -5 baterías": r.status_code == 200 and r.json()["total_cent"] < 0,
        "Entrar con una cookie rota": rota.get("/pedidos/1001").status_code == 200,
        "Dependencia con fallos conocidos": "jinja2==2.10"
        in (AQUI / carpeta / "requirements.txt").read_text("utf-8"),
    }


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    os.environ["LAB_CLAVE_SESION"] = os.urandom(16).hex()
    antes = ataques("laboratorio")
    despues = ataques("corregido") if (AQUI / "corregido").exists() else {}
    print(f"{'Ataque':44}Laboratorio  Corregido")
    for nombre, entra in antes.items():
        ahora = {True: "entra", False: "parado", None: "falta"}[despues.get(nombre)]
        print(f"{nombre:44}{'entra' if entra else 'parado':13}{ahora}")
    sys.exit(not all(antes.values()) or any(despues.values()))
