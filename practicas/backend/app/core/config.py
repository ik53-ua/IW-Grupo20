"""Configuración de la aplicación leída del entorno y de .env."""

from functools import lru_cache
from pathlib import Path
from urllib.parse import quote_plus

from pydantic_settings import BaseSettings, SettingsConfigDict

# Ruta absoluta a practicas/backend, para que .env se encuentre sin importar
# desde qué directorio se lance uvicorn.
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Ajustes de la aplicación con valores por defecto para desarrollo local."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Aplicación
    app_name: str = "MODAHUB API"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = False
    api_prefix: str = "/api"

    # PostgreSQL
    postgres_user: str = "modahub"
    postgres_password: str = "modahub"
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "modahub"

    # CORS
    backend_cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    # Seguridad / JWT
    jwt_secret_key: str = "dev-secret-cambiar-en-produccion"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    @property
    def database_url(self) -> str:
        """URL SQLAlchemy asíncrona para PostgreSQL (driver asyncpg)."""
        user = quote_plus(self.postgres_user)
        password = quote_plus(self.postgres_password)
        return (
            f"postgresql+asyncpg://{user}:{password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


@lru_cache
def get_settings() -> Settings:
    """Devuelve una única instancia de Settings durante toda la ejecución."""
    return Settings()


settings = get_settings()
