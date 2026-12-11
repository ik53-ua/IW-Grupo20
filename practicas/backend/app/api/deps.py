"""Dependencias de autenticación y autorización por roles."""

from typing import Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models import RolUsuario, TokenRevocado, Usuario

bearer_scheme = HTTPBearer(
    auto_error=False,
    description="JWT devuelto por POST /api/auth/login (cabecera: Bearer <token>).",
)

CREDENTIALS_EXCEPTION = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Credenciales no válidas o token caducado.",
    headers={"WWW-Authenticate": "Bearer"},
)


async def get_token_payload(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict[str, Any]:
    """Extrae y valida el JWT de la cabecera Authorization."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise CREDENTIALS_EXCEPTION

    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.PyJWTError:
        raise CREDENTIALS_EXCEPTION from None

    if payload.get("type") != "access" or not payload.get("sub") or not payload.get("jti"):
        raise CREDENTIALS_EXCEPTION

    return payload


async def get_current_user(
    payload: dict[str, Any] = Depends(get_token_payload),
    db: AsyncSession = Depends(get_db),
) -> Usuario:
    """Devuelve el usuario autenticado, activo y con el token no revocado."""
    try:
        user_id = int(payload["sub"])
    except (TypeError, ValueError):
        raise CREDENTIALS_EXCEPTION from None

    usuario = await db.get(Usuario, user_id)
    if usuario is None:
        raise CREDENTIALS_EXCEPTION

    if not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="La cuenta está desactivada.",
        )

    revocado = await db.scalar(
        select(TokenRevocado.id).where(TokenRevocado.jti == payload["jti"])
    )
    if revocado is not None:
        raise CREDENTIALS_EXCEPTION

    return usuario


async def require_admin(
    current_user: Usuario = Depends(get_current_user),
) -> Usuario:
    """Restringe el acceso a usuarios con rol ADMIN."""
    if current_user.rol != RolUsuario.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requiere rol de administrador.",
        )
    return current_user
