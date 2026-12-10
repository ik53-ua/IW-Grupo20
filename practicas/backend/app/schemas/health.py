"""Esquemas del endpoint de salud."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Estado de la API y de su conexión con PostgreSQL."""

    status: Literal["ok", "degraded"] = Field(
        description="ok si todos los componentes responden; degraded si alguno falla."
    )
    service: str = Field(description="Nombre del servicio.")
    version: str = Field(description="Versión de la API.")
    environment: str = Field(description="Entorno de ejecución (development, production...).")
    database: Literal["ok", "error"] = Field(
        description="Resultado de la comprobación contra PostgreSQL."
    )
    timestamp: datetime = Field(description="Momento de la comprobación (UTC).")
