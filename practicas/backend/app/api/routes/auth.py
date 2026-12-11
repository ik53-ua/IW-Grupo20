"""Registro, login/logout con JWT y datos del usuario autenticado."""

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_token_payload
from app.core.security import (
    create_access_token,
    hash_password,
    password_needs_rehash,
    verify_password,
)
from app.db.session import get_db
from app.models import RolUsuario, TokenRevocado, Usuario
from app.schemas.auth import LoginRequest, RegistroRequest, TokenResponse, UsuarioOut

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post(
    "/register",
    response_model=UsuarioOut,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar una cuenta de cliente",
    description=(
        "Crea una cuenta con rol CLIENTE. El correo debe ser único y la contraseña "
        "tener al menos 8 caracteres; se almacena siempre con hash Argon2."
    ),
    responses={409: {"description": "Ya existe una cuenta con ese correo."}},
)
async def register(
    payload: RegistroRequest,
    db: AsyncSession = Depends(get_db),
) -> UsuarioOut:
    email = payload.email.strip().lower()

    exists = await db.scalar(
        select(Usuario.id).where(func.lower(Usuario.email) == email)
    )
    if exists is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una cuenta con ese correo electrónico.",
        )

    usuario = Usuario(
        email=email,
        password_hash=hash_password(payload.password),
        nombre=payload.nombre.strip(),
        apellidos=payload.apellidos.strip() if payload.apellidos else None,
        telefono=payload.telefono.strip() if payload.telefono else None,
        rol=RolUsuario.CLIENTE,
        activo=True,
    )
    db.add(usuario)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una cuenta con ese correo electrónico.",
        ) from None

    await db.refresh(usuario)
    return UsuarioOut.model_validate(usuario)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Iniciar sesión",
    description=(
        "Valida el correo y la contraseña y devuelve un JWT de acceso. "
        "Las cuentas con `activo = false` son rechazadas."
    ),
    responses={401: {"description": "Credenciales incorrectas."}},
)
async def login(
    payload: LoginRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    email = payload.email.strip().lower()
    usuario = await db.scalar(
        select(Usuario).where(func.lower(Usuario.email) == email)
    )

    if usuario is None or not verify_password(payload.password, usuario.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="La cuenta está desactivada. Contacta con soporte.",
        )

    if password_needs_rehash(usuario.password_hash):
        usuario.password_hash = hash_password(payload.password)
        await db.commit()
        await db.refresh(usuario)

    token, expires_at, _ = create_access_token(
        subject=usuario.id,
        rol=usuario.rol.value,
    )
    expires_in = max(
        0,
        int((expires_at - datetime.now(timezone.utc)).total_seconds()),
    )

    return TokenResponse(
        access_token=token,
        expires_in=expires_in,
        user=UsuarioOut.model_validate(usuario),
    )


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cerrar sesión",
    description=(
        "Invalida el JWT utilizado añadiendo su `jti` a la denylist hasta que caduque. "
        "El cliente debe borrar además el token almacenado."
    ),
)
async def logout(
    payload: dict[str, Any] = Depends(get_token_payload),
    current_user: Usuario = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Response:
    expires_at = datetime.fromtimestamp(
        int(payload["exp"]), tz=timezone.utc
    )

    # Limpieza oportunista de revocaciones ya caducadas.
    await db.execute(
        delete(TokenRevocado).where(TokenRevocado.expira_en < datetime.now(timezone.utc))
    )
    db.add(
        TokenRevocado(
            jti=str(payload["jti"]),
            usuario_id=current_user.id,
            expira_en=expires_at,
        )
    )

    try:
        await db.commit()
    except IntegrityError:
        # El token ya estaba revocado: el resultado es el mismo (204).
        await db.rollback()

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/me",
    response_model=UsuarioOut,
    summary="Datos del usuario autenticado",
    description="Devuelve la cuenta asociada al JWT enviado en la cabecera Authorization.",
)
async def me(current_user: Usuario = Depends(get_current_user)) -> UsuarioOut:
    return UsuarioOut.model_validate(current_user)
