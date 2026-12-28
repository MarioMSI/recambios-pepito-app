"""Compatibilidad entre coche y pieza. Es una regla del negocio y no se le pregunta al modelo."""

import re
import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class Coche:
    modelo: str
    ano: int | None = None
    motor: str | None = None

    def __str__(self) -> str:
        return " ".join(str(x) for x in (self.modelo, self.motor, self.ano) if x)


MODELOS = {
    "ibiza": "Seat Ibiza",
    "leon": "Seat León",
    "mii": "Seat Mii",
    "polo": "VW Polo",
    "golf": "VW Golf",
    "up": "VW Up",
    "fabia": "Skoda Fabia",
    "octavia": "Skoda Octavia",
    "citigo": "Skoda Citigo",
}
GRUPO = ("Seat", "VW", "Skoda")


def llano(texto: str) -> str:
    """Minúsculas y sin tildes, para comparar."""
    sin = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin if unicodedata.category(c) != "Mn")


def leer_coche(texto: str) -> Coche | None:
    """Saca el coche de una frase. Devuelve None si no se reconoce, para poder preguntarlo."""
    t = llano(texto)
    modelo = next((v for k, v in MODELOS.items() if re.search(rf"\b{k}\b", t)), None)
    if not modelo:
        return None
    ano = re.search(r"\b(19[89]\d|20[0-3]\d)\b", t)
    motor = re.search(r"\b(\d[.,]\d)\s*(tsi|tdi|mpi)?\b", t)
    texto_motor = f"{motor[1].replace(',', '.')} {(motor[2] or '').upper()}".strip() if motor else None
    return Coche(modelo, int(ano[1]) if ano else None, texto_motor)


def es_compatible(compatible: str, coche: Coche) -> bool | None:
    """True o False si la ficha lo dice. None si la ficha no llega a ese detalle y hay que avisar."""
    if not compatible:
        return None
    corto = llano(coche.modelo.split()[-1])
    marca = llano(coche.modelo.split()[0])
    tramos = [llano(x) for x in re.split(r",", compatible)]
    propios = [x for x in tramos if re.search(rf"\b{corto}\b", x)]
    if not propios:
        nombra_modelos = any(re.search(rf"\b{k}\b", x) for x in tramos for k in MODELOS)
        if nombra_modelos:
            return False
        return True if marca in llano(compatible) else None
    dudas = False
    for tramo in propios:
        anos = re.search(r"(\d{4})-(\d{4})", tramo)
        motores = re.findall(r"\d\.\d", tramo)
        if anos and coche.ano and not int(anos[1]) <= coche.ano <= int(anos[2]):
            continue
        if motores and coche.motor and not _motor_encaja(motores, tramo, coche.motor):
            continue
        dudas = bool(anos and not coche.ano) or bool(motores and not coche.motor)
        return None if dudas else True
    return False


def _motor_encaja(motores: list[str], tramo: str, motor: str) -> bool:
    cilindrada, _, tipo = llano(motor).partition(" ")
    if tipo and ("tsi" in tramo or "tdi" in tramo) and tipo not in tramo:
        return False
    return min(motores) <= cilindrada <= max(motores) if "-" in tramo else cilindrada in motores
