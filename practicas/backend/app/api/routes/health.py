"""Endpoint de salud: comprueba la API y la conexión con PostgreSQL."""

import logging
from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import get_db
from app.schemas.health import HealthResponse

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Salud"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Estado del servicio",
    description=(
        "Comprueba que la API está operativa y que puede ejecutar una consulta "
        "sencilla contra PostgreSQL. Devuelve 503 si la base de datos no responde."
    ),
    responses={
        503: {
            "model": HealthResponse,
            "description": "La API responde, pero PostgreSQL no está disponible.",
        }
    },
)
async def health_check(
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> HealthResponse:
    """Devuelve el estado de la API y de la base de datos."""
    database_status: Literal["ok", "error"] = "ok"

    try:
        await db.execute(text("SELECT 1"))
    except (SQLAlchemyError, OSError, TimeoutError):
        logger.exception("La comprobación de salud de PostgreSQL ha fallado")
        database_status = "error"
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    overall_status: Literal["ok", "degraded"] = (
        "ok" if database_status == "ok" else "degraded"
    )

    return HealthResponse(
        status=overall_status,
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
        database=database_status,
        timestamp=datetime.now(timezone.utc),
    )
