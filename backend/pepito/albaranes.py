"""Entrada de mercancía. Un albarán tiene siempre el mismo formato y aquí no hace falta ningún modelo."""

import re

from sqlalchemy.orm import Session

from pepito.modelos import Auditoria, Pieza, Usuario

LINEA = re.compile(r"\b([A-Z]{2}-\d{3})\b.*?(?:x\s*|uds?\.?\s*|\s)(\d{1,4})\b(?:\s*uds?\.?)?\s*$", re.I)
MUCHAS = 100


def leer(s: Session, texto: str) -> list[dict]:
    """Propone las líneas. No toca las existencias."""
    salida = []
    for cruda in filter(None, map(str.strip, texto.splitlines())):
        m = LINEA.search(cruda)
        if not m:
            if re.search(r"[A-Z]{2}-?\d{2,}", cruda, re.I):
                salida.append(
                    {"texto": cruda, "ref": None, "unidades": 0, "problema": "No se entiende la línea"}
                )
            continue
        ref, unidades = m[1].upper(), int(m[2])
        p = s.get(Pieza, ref)
        problema = (
            "No está en el catálogo" if p is None
            else f"{unidades} unidades son muchas, revísalo" if unidades > MUCHAS
            else "Cantidad vacía" if unidades == 0
            else None
        )  # fmt: skip
        salida.append(
            {
                "texto": cruda, "ref": ref, "unidades": unidades, "problema": problema,
                "nombre": p.nombre if p else None, "stock": p.stock if p else None,
            }
        )  # fmt: skip
    return salida


def aplicar(s: Session, empleado: Usuario, lineas: list[tuple[str, int]]) -> int:
    """Suma las existencias. O entran todas las líneas o no entra ninguna."""
    for ref, unidades in lineas:
        p = s.get(Pieza, ref, with_for_update=True)
        if p is None or not 1 <= unidades <= MUCHAS:
            raise ValueError(f"La línea de {ref} no es válida")
        p.stock += unidades
        s.add(
            Auditoria(
                actor=empleado.email, accion="stock.entrada", objeto=ref,
                detalle={"unidades": str(unidades)}, aprobado_por=empleado.email,
            )
        )  # fmt: skip
    return len(lineas)
