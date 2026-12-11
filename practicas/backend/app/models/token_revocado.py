"""Tokens JWT revocados explícitamente al cerrar sesión."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class TokenRevocado(Base):
    """Denylist de tokens: permite que el logout invalide un JWT antes de caducar."""

    __tablename__ = "token_revocado"

    id: Mapped[int] = mapped_column(primary_key=True)
    jti: Mapped[str] = mapped_column(String(36), unique=True, index=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuario.id", ondelete="CASCADE"), index=True
    )
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    revocado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
