"""Cerebro de reglas. Sin red, sin claves y siempre igual. Es el respaldo en clase y el que usan los tests.

No es un modelo de lenguaje y la interfaz lo dice. Decide con palabras clave y redacta con plantillas.
"""

import re
from collections.abc import Iterator

from pepito.catalogo.coches import leer_coche, llano
from pepito.llm.puerto import Contexto, Decision, Uso

DEVOLVER = r"devol|devuelv|reembols"
PEDIDO = r"\bpedid|\bpp-?\d|donde esta|cuando llega|seguimiento"
POLITICA = r"\benvi(o|os|ais)\b|garantia|horario|telefono|plazo|montais|gastos de|contact"
SALUDO = r"^(hola|buenas|buenos dias|buenas tardes|gracias|ok|vale|perfecto|genial)[\s!.,]*$"


class CerebroAula:
    proveedor = "aula"

    def __init__(self) -> None:
        self.ultimo_uso = Uso()

    def decidir(self, c: Contexto) -> Decision:
        self.ultimo_uso = Uso()
        t, hechas = llano(c.mensaje), {o["accion"] for o in c.observaciones}
        # Una devolución se cuenta en varios mensajes. Se lee el tramo abierto entero.
        abierto = [m for m in c.historial if m["rol"] == "cliente" and not m.get("cerrado")]
        todo = llano(" . ".join([m["texto"] for m in abierto] + [c.mensaje]))
        if "solicitar_devolucion" in hechas:
            return Decision(accion="responder", razon="La solicitud ya tiene respuesta")
        if re.search(DEVOLVER, todo) and not re.search(POLITICA, t) and _sigue_devolviendo(c, t):
            return self._devolver(c, todo, hechas)
        if hechas:
            return Decision(accion="responder", razon="Ya hay datos para contestar")
        if re.match(SALUDO, t):
            return Decision(accion="responder", razon="Es un saludo")
        if re.search(PEDIDO, t):
            return Decision(accion="consultar_pedidos", razon="Pregunta por un pedido", pedido=_pedido(t))
        if re.search(POLITICA, t):
            return Decision(
                accion="consultar_politica", razon="Pregunta por las condiciones", consulta=c.mensaje
            )
        coche = leer_coche(c.mensaje)
        return Decision(
            accion="buscar_piezas",
            razon="Describe un síntoma o una pieza",
            consulta=c.mensaje,
            coche=str(coche) if coche else None,
        )

    @staticmethod
    def _devolver(c: Contexto, todo: str, hechas: set[str]) -> Decision:
        if "consultar_pedidos" not in hechas:
            return Decision(accion="consultar_pedidos", razon="Antes de devolver hay que ver el pedido")
        pedidos = next(o for o in c.observaciones if o["accion"] == "consultar_pedidos")["pedidos"]
        lineas = [(p["id"], x) for p in pedidos if p["estado"] == "entregado" for x in p["lineas"]]
        dicho = [(p, x) for p, x in lineas if p.lower() in todo or x["ref"].lower() in todo]
        concretas = [(p, x) for p, x in dicho if x["ref"].lower() in todo] or dicho
        if not concretas:
            nombradas = [
                (p, x) for p, x in lineas if any(w[:5] in todo for w in llano(x["nombre"]).split()[:1])
            ]
            concretas = nombradas if len(nombradas) == 1 else []
        if len(concretas) != 1:
            return Decision(
                accion="preguntar", razon="No sé qué pieza es", pregunta="¿Qué pieza quieres devolver?"
            )
        pedido, linea = concretas[0]
        montada, caja = _montada(todo), _caja(todo)
        solo = _solo_pregunta(c)
        if montada is None and solo == "montar":
            montada = _si_no(llano(c.mensaje))
        if caja is None and solo == "caja":
            caja = _si_no(llano(c.mensaje))
        if montada is None or caja is None:
            faltan = [
                q
                for q, v in (("¿La has llegado a montar?", montada), ("¿Conservas la caja original?", caja))
                if v is None
            ]
            return Decision(
                accion="preguntar",
                razon="Faltan datos para valorar la devolución",
                pregunta=" ".join(faltan),
                pedido=pedido,
                ref=linea["ref"],
            )
        return Decision(
            accion="solicitar_devolucion",
            razon="Están todos los datos",
            pedido=pedido,
            ref=linea["ref"],
            motivo=_motivo(c),
            montada=montada,
            embalaje_original=caja,
        )

    def redactar(self, c: Contexto) -> Iterator[str]:
        self.ultimo_uso = Uso()
        yield from re.findall(r"\S+\s*", self._texto(c))

    @staticmethod
    def _texto(c: Contexto) -> str:
        if not c.observaciones:
            return f"¡Hola, {c.nombre}! Cuéntame qué le pasa al coche o qué pieza buscas."
        o = c.observaciones[-1]
        match o["accion"]:
            case "buscar_piezas":
                return _texto_piezas(o)
            case "consultar_pedidos":
                if not o["pedidos"]:
                    return "No encuentro ese pedido en tu cuenta."
                p = o["pedidos"][0]
                return f"Tu pedido {p['id']} está {p['estado']}. " + (
                    "Aquí tienes también los demás." if len(o["pedidos"]) > 1 else ""
                )
            case "consultar_politica":
                return (
                    o["textos"][0]["texto"]
                    if o["textos"]
                    else ("Eso no lo tengo por escrito. Pregunta en el mostrador y te lo confirman.")
                )
        return "Eso no lo sé. Te paso con el mostrador."


def _texto_piezas(o: dict) -> str:
    if not o["piezas"]:
        return "No tengo ninguna pieza que encaje con eso. Dame algún detalle más o pregunta en el mostrador."
    p = o["piezas"][0]
    texto = f"Yo miraría primero {p['nombre'][0].lower() + p['nombre'][1:]}, por {p['precio']}. "
    texto += f"Quedan {p['stock']} en la tienda. " if p["stock"] else "Ahora mismo está sin existencias. "
    if p["compatible"] is None:
        return texto + "Antes de pedirla, dime modelo, motor y año para confirmar que le vale a tu coche."
    return texto + (f"Le vale a tu {o['coche']}." if o["coche"] else "")


def _pedido(t: str) -> str | None:
    m = re.search(r"pp-?(\d{4})", t)
    return f"PP-{m[1]}" if m else None


def _ultima_pregunta(c: Contexto) -> str:
    ultimo = c.historial[-1] if c.historial else {}
    return llano(ultimo.get("texto", "")) if ultimo.get("rol") == "pepito" else ""


def _solo_pregunta(c: Contexto) -> str | None:
    """Con una sola pregunta en el aire, un «sí» o un «no» se entienden. Con dos, no."""
    p = _ultima_pregunta(c)
    return None if ("montar" in p) == ("caja" in p) else "montar" if "montar" in p else "caja"


def _si_no(t: str) -> bool | None:
    m = re.match(r"(si|claro|no)\b", t)
    return None if not m else m[1] != "no"


def _sigue_devolviendo(c: Contexto, t: str) -> bool:
    """Deja cambiar de tema a mitad de una devolución."""
    if re.search(DEVOLVER, t) or re.search(r"pp-?\d{4}|[a-z]{2}-\d{3}", t) or len(t.split()) <= 3:
        return True
    return "?" in _ultima_pregunta(c) and (_montada(t) is not None or _caja(t) is not None)


def _montada(t: str) -> bool | None:
    if re.search(
        r"sin montar|no (la|lo|las|los) he (llegado a )?mont|no esta montad|no,? no la he|sin estrenar", t
    ):
        return False
    return (
        True
        if re.search(r"(la|lo|las|los) (he montado|monte)|ya montad|esta montad|si,? la he montado", t)
        else None
    )


def _caja(t: str) -> bool | None:
    if re.search(
        r"sin (la )?(caja|embalaje)|no (tengo|conservo|guardo) (la |el )?(caja|embalaje)|tire la caja", t
    ):
        return False
    return True if re.search(r"\bcaja\b|embalaje|sin abrir|precintad", t) else None


def _motivo(c: Contexto) -> str:
    previos = [m["texto"] for m in c.historial if m["rol"] == "cliente" and not m.get("cerrado")]
    return next((m for m in [*previos, c.mensaje] if re.search(DEVOLVER, llano(m))), c.mensaje)[:300]
