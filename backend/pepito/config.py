"""Configuración por entorno. Ningún secreto tiene valor por defecto."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

RAIZ = Path(__file__).resolve().parents[2]


class Ajustes(BaseSettings):
    """Variables `PEPITO_*`, leídas del entorno o del archivo `.env` de la raíz."""

    model_config = SettingsConfigDict(env_prefix="PEPITO_", env_file=RAIZ / ".env", extra="ignore")

    entorno: Literal["local", "staging", "produccion"] = "local"
    base_datos: str = f"sqlite:///{(RAIZ / 'datos' / 'pepito.db').as_posix()}"
    # «aula» responde con reglas, sin red ni coste. Es el respaldo si una API falla en directo.
    proveedor: Literal["aula", "openai", "anthropic"] = "aula"
    openai_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None
    clave_sesion: SecretStr | None = None
    sentry_dsn: SecretStr | None = None
    origen_web: str = "http://localhost:5173"
    coste_maximo_turno_usd: float = 0.10

    @property
    def es_postgres(self) -> bool:
        return self.base_datos.startswith("postgresql")


@lru_cache
def ajustes() -> Ajustes:
    return Ajustes()
