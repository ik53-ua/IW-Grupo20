"""Esquemas de entrada y salida para la autenticación."""

from datetime import datetime
from typing import Literal

from email_validator import EmailNotValidError, validate_email
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.config import settings
from app.core.security import validate_password_strength
from app.models.enums import RolUsuario

PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128


def _normalize_email(value: str) -> str:
    """Valida el correo y lo normaliza a minúsculas.

    Permite dominios reservados (``.test``) solo en desarrollo/pruebas, que es
    donde viven las cuentas demo de los seeds.
    """
    try:
        result = validate_email(
            value,
            check_deliverability=False,
            test_environment=settings.environment.strip().lower()
            in {"development", "test", "testing"},
        )
    except EmailNotValidError as exc:
        raise ValueError(str(exc)) from exc
    return result.normalized.lower()


class _EmailPayload(BaseModel):
    email: str = Field(description="Correo electrónico de la cuenta.")

    @field_validator("email")
    @classmethod
    def validate_email_field(cls, value: str) -> str:
        return _normalize_email(value)


class RegistroRequest(_EmailPayload):
    """Datos para crear una cuenta de cliente."""

    password: str = Field(
        min_length=PASSWORD_MIN_LENGTH,
        max_length=PASSWORD_MAX_LENGTH,
        description="Contraseña en claro (mínimo 8 caracteres).",
    )
    nombre: str = Field(min_length=1, max_length=80)
    apellidos: str | None = Field(default=None, max_length=120)
    telefono: str | None = Field(default=None, max_length=20)

    @field_validator("password")
    @classmethod
    def validate_password_field(cls, value: str) -> str:
        return validate_password_strength(value)


class LoginRequest(_EmailPayload):
    """Credenciales de acceso."""

    password: str = Field(min_length=1, max_length=PASSWORD_MAX_LENGTH)


class UsuarioOut(BaseModel):
    """Datos públicos de un usuario (nunca incluye el hash de la contraseña)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    nombre: str
    apellidos: str | None
    rol: RolUsuario
    activo: bool
    fecha_registro: datetime


class TokenResponse(BaseModel):
    """Respuesta de un login correcto."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int = Field(description="Segundos de validez del token.")
    user: UsuarioOut
