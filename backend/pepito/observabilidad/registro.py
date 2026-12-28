"""Logs en JSON, uno por línea. Llevan el identificador del turno para seguirlo de punta a punta."""

import json
import logging
import sys
from datetime import UTC, datetime

from pepito.config import Ajustes
from pepito.seguridad.guardarrailes import SECRETO

log = logging.getLogger("pepito")


class EnJson(logging.Formatter):
    def format(self, r: logging.LogRecord) -> str:
        dato = {
            "momento": datetime.now(UTC).isoformat(timespec="milliseconds"),
            "nivel": r.levelname,
            "evento": r.getMessage(),
        } | getattr(r, "datos", {})
        if r.exc_info:
            dato["error"] = self.formatException(r.exc_info)
        return SECRETO.sub("[secreto oculto]", json.dumps(dato, ensure_ascii=False, default=str))


def apuntar(evento: str, *, nivel: int = logging.INFO, **datos: object) -> None:
    log.log(nivel, evento, extra={"datos": datos})


def arrancar(a: Ajustes) -> None:
    salida = logging.StreamHandler(sys.stdout)
    salida.setFormatter(EnJson())
    log.handlers, log.propagate = [salida], False
    log.setLevel(logging.INFO)
    if a.sentry_dsn:
        import sentry_sdk

        # Sin datos personales. Las conversaciones se quedan en nuestra base de datos.
        sentry_sdk.init(
            a.sentry_dsn.get_secret_value(),
            environment=a.entorno,
            data_collection={
                "user_info": False,
                "http_bodies": [],
                "gen_ai": {"inputs": False, "outputs": False},
            },
        )
