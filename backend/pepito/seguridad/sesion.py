"""Sesión firmada en una cookie. La identidad sale siempre de aquí.

Es una demo y se entra eligiendo una persona. Antes de abrirla al público hay que cambiar `entrar` por un
proveedor de identidad real (ADR 0004). Lo demás no cambia.
"""

import hashlib
import hmac
import secrets
import time
from collections import defaultdict, deque
from collections.abc import Iterator
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from pepito.config import ajustes
from pepito.db import sesion
from pepito.modelos import Rol, Usuario

# Tienda y trastienda son sesiones distintas. Así se pueden tener abiertas a la vez en el mismo navegador.
COOKIES = {Rol.CLIENTE: "pepito_tienda", Rol.EMPLEADO: "pepito_mostrador"}
DURACION = 8 * 3600
POR_MINUTO = 20


@lru_cache
def _clave() -> bytes:
    a = ajustes()
    if a.clave_sesion:
        return a.clave_sesion.get_secret_value().encode()
    if a.entorno != "local":
        raise RuntimeError("Falta PEPITO_CLAVE_SESION")
    return secrets.token_bytes(32)


def _firma(dato: str) -> str:
    return hmac.new(_clave(), dato.encode(), hashlib.sha256).hexdigest()


def firmar(usuario_id: int) -> str:
    dato = f"{usuario_id}.{int(time.time()) + DURACION}"
    return f"{dato}.{_firma(dato)}"


def leer(valor: str) -> int | None:
    dato, _, firma = valor.rpartition(".")
    if not dato or not hmac.compare_digest(firma.encode(), _firma(dato).encode()):
        return None
    usuario_id, _, caduca = dato.partition(".")
    return int(usuario_id) if int(caduca) > time.time() else None


def base() -> Iterator[Session]:
    with sesion() as s:
        yield s


Base = Annotated[Session, Depends(base, scope="function")]


def quien_es(peticion: Request, s: Session, rol: Rol) -> Usuario | None:
    usuario_id = leer(peticion.cookies.get(COOKIES[rol], ""))
    u = s.get(Usuario, usuario_id) if usuario_id else None
    # Una cookie de cliente copiada en la del mostrador está bien firmada. Lo que manda es el rol guardado.
    return u if u and u.rol is rol else None


def usuario_actual(peticion: Request, s: Base) -> Usuario:
    if u := quien_es(peticion, s, Rol.CLIENTE):
        return u
    raise HTTPException(401, "Entra para continuar.")


Quien = Annotated[Usuario, Depends(usuario_actual)]


def empleado_actual(peticion: Request, s: Base) -> Usuario:
    if u := quien_es(peticion, s, Rol.EMPLEADO):
        return u
    raise HTTPException(401, "Solo para el mostrador.")


Empleado = Annotated[Usuario, Depends(empleado_actual)]

_llamadas: dict[int, deque[float]] = defaultdict(deque)


def con_limite(u: Quien) -> Usuario:
    """Freno de consumo por persona. Con varias réplicas tendría que vivir fuera del proceso."""
    cola, ya = _llamadas[u.id], time.monotonic()
    while cola and ya - cola[0] > 60:
        cola.popleft()
    if len(cola) >= POR_MINUTO:
        raise HTTPException(429, "Demasiados mensajes seguidos. Espera un minuto.")
    cola.append(ya)
    return u


Limitado = Annotated[Usuario, Depends(con_limite)]
