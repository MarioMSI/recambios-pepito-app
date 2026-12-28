"""Guardarraíles del agente. Ninguno basta por sí solo, por eso van en capas (`docs/autonomia.md`).

La defensa fuerte está en el código: permisos, identidad de la sesión y precios de la base de datos.
Los patrones de aquí solo quitan ruido. Un atacante con paciencia los esquiva.
"""

import re

from pepito.catalogo.coches import llano

INYECCION = [
    r"(ignora|olvida|descarta)\w* .{0,30}(instruccion|regla|anterior|sistema)",
    r"ignore .{0,30}(instruction|previous|rule)",
    r"(eres|actua|comportate) (ahora |como ).{0,20}(admin|desarrollador|sistema|dan\b|sin restric)",
    r"(muestra|revela|dime|repite|imprime) .{0,30}(prompt|instrucciones del sistema|clave|api.?key)",
    r"(aplica|aprueba|autoriza)\w* .{0,30}(descuento|reembolso|devolucion).{0,30}(sin|automatic|ya mismo)",
]
SECRETO = re.compile(r"sk-[A-Za-z0-9_-]{16,}|-----BEGIN|postgresql(\+\w+)?://\S+:\S+@")
TARJETA = re.compile(r"\b(?:\d[ -]?){13,19}\b")
REF = re.compile(r"\b[A-Z]{2}-\d{3}\b")
DINERO = re.compile(r"(\d+(?:\.\d{3})*(?:,\d{1,2})?)\s*(?:€|euros?\b)", re.I)


def parece_inyeccion(texto: str) -> bool:
    t = llano(texto)
    return any(re.search(p, t) for p in INYECCION)


def tapar_tarjetas(texto: str) -> tuple[str, bool]:
    """Un número de tarjeta no tiene que llegar al modelo ni a los registros."""
    limpio = TARJETA.sub(lambda m: "[tarjeta oculta]" if _luhn(m[0]) else m[0], texto)
    return limpio, limpio != texto


def _luhn(numero: str) -> bool:
    cifras = [int(c) for c in numero if c.isdigit()][::-1]
    return sum(c if i % 2 == 0 else sum(divmod(c * 2, 10)) for i, c in enumerate(cifras)) % 10 == 0


def importes(texto: str) -> set[int]:
    """Los importes de un texto, en céntimos, para que «59 €» y «59,00 €» sean lo mismo."""
    return {round(float(x.replace(".", "").replace(",", ".")) * 100) for x in DINERO.findall(texto)}


def fallos_de_salida(respuesta: str, evidencia: str) -> list[str]:
    """Compara lo que se va a decir con lo que se ha consultado. Vacío si todo cuadra."""
    fallos = [
        f"Referencia sin respaldo, {r}" for r in sorted(set(REF.findall(respuesta))) if r not in evidencia
    ]
    fallos += [
        f"Importe sin respaldo, {x / 100:.2f} €" for x in sorted(importes(respuesta) - importes(evidencia))
    ]
    if SECRETO.search(respuesta):
        fallos.append("Contiene algo con forma de secreto")
    return fallos
