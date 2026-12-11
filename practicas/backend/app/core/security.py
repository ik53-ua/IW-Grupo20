"""Hash de contraseñas (Argon2) y emisión/validación de tokens JWT."""

import re
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

from app.core.config import settings

_password_hasher = PasswordHasher()

PASSWORD_MIN_LENGTH = 8

_WEAK_WORDS = (
    "password",
    "contraseña",
    "contrasena",
    "qwerty",
    "admin",
    "welcome",
    "iloveyou",
)
_SEQUENCES = (
    "0123456789",
    "9876543210",
    "abcdefghijklmnopqrstuvwxyz",
    "zyxwvutsrqponmlkjihgfedcba",
)


def find_weak_password_reason(password: str) -> str | None:
    """Detecta patrones fáciles de adivinar y explica el motivo."""
    lowered = password.lower()

    if any(word in lowered for word in _WEAK_WORDS):
        return "evita palabras comunes como «password», «admin» o «qwerty»"

    for sequence in _SEQUENCES:
        for start in range(len(sequence) - 3):
            if sequence[start : start + 4] in lowered:
                return "evita secuencias consecutivas como «1234» o «abcd»"

    if re.search(r"(.)\1{3,}", password):
        return "evita repetir el mismo carácter cuatro veces o más"

    return None


def validate_password_strength(password: str) -> str:
    """Valida la política de contraseñas y devuelve la contraseña si es válida.

    Se lanza ``ValueError`` (Pydantic lo convierte en 422) con todos los
    requisitos incumplidos para que el cliente pueda mostrarlos.
    """
    problems: list[str] = []

    if len(password) < PASSWORD_MIN_LENGTH:
        problems.append(f"al menos {PASSWORD_MIN_LENGTH} caracteres")
    if not re.search(r"[A-Z]", password):
        problems.append("al menos una mayúscula")
    if not re.search(r"[0-9]", password):
        problems.append("al menos un número")
    if not re.search(r"[^A-Za-z0-9]", password):
        problems.append("al menos un carácter especial")

    weak_reason = find_weak_password_reason(password)
    if weak_reason:
        problems.append(weak_reason)

    if problems:
        raise ValueError("La contraseña no es segura: " + "; ".join(problems) + ".")

    return password



def hash_password(password: str) -> str:
    """Devuelve el hash Argon2 de una contraseña en claro."""
    return _password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Comprueba una contraseña contra su hash sin propagar errores internos."""
    try:
        return _password_hasher.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def password_needs_rehash(password_hash: str) -> bool:
    """Indica si el hash se generó con parámetros antiguos de Argon2."""
    try:
        return _password_hasher.check_needs_rehash(password_hash)
    except InvalidHashError:
        return False


def create_access_token(
    *,
    subject: int | str,
    rol: str,
    expires_delta: timedelta | None = None,
) -> tuple[str, datetime, str]:
    """Crea un JWT de acceso y devuelve (token, caducidad, jti)."""
    now = datetime.now(timezone.utc)
    expires_at = now + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    jti = str(uuid4())

    payload = {
        "sub": str(subject),
        "rol": rol,
        "type": "access",
        "jti": jti,
        "iat": now,
        "exp": expires_at,
    }
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)

    return token, expires_at, jti


def decode_access_token(token: str) -> dict[str, Any]:
    """Valida la firma y la caducidad del JWT y devuelve sus claims."""
    return jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )
