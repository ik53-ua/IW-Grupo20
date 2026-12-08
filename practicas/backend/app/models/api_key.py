"""API Keys de la API REST externa, acotadas por categorías."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.catalogo import Categoria
    from app.models.usuario import Usuario


class ApiKey(Base):
    __tablename__ = "api_key"
    __table_args__ = (
        CheckConstraint("limite_minuto > 0", name="limite_minuto_positivo"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    admin_id: Mapped[int] = mapped_column(
        ForeignKey("usuario.id", ondelete="RESTRICT"), index=True
    )
    nombre_cliente: Mapped[str] = mapped_column(String(100))
    prefijo: Mapped[str] = mapped_column(String(16))
    # SHA-256 en hexadecimal (64 caracteres); la clave en claro nunca se guarda.
    clave_hash: Mapped[str] = mapped_column(String(64), unique=True)
    limite_minuto: Mapped[int] = mapped_column(Integer, server_default=text("60"))
    activa: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    ultimo_uso: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    admin: Mapped["Usuario"] = relationship()
    categorias: Mapped[list["Categoria"]] = relationship(
        secondary="api_key_categoria", viewonly=True
    )
    accesos: Mapped[list["ApiKeyCategoria"]] = relationship(
        back_populates="api_key", cascade="all, delete-orphan", passive_deletes=True
    )


class ApiKeyCategoria(Base):
    __tablename__ = "api_key_categoria"
    __table_args__ = (UniqueConstraint("api_key_id", "categoria_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    api_key_id: Mapped[int] = mapped_column(
        ForeignKey("api_key.id", ondelete="CASCADE")
    )
    categoria_id: Mapped[int] = mapped_column(
        ForeignKey("categoria.id", ondelete="CASCADE"), index=True
    )

    api_key: Mapped["ApiKey"] = relationship(back_populates="accesos")
    categoria: Mapped["Categoria"] = relationship()
