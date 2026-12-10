"""Usuarios y su libreta de direcciones."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, String, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import RolUsuario, rol_usuario_enum

if TYPE_CHECKING:
    from app.models.cliente import Carrito, Deseo, Resena
    from app.models.pedido import Pedido


class Usuario(Base):
    __tablename__ = "usuario"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    nombre: Mapped[str] = mapped_column(String(80))
    apellidos: Mapped[str | None] = mapped_column(String(120))
    telefono: Mapped[str | None] = mapped_column(String(20))
    rol: Mapped[RolUsuario] = mapped_column(
        rol_usuario_enum, server_default=RolUsuario.CLIENTE.value
    )
    activo: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    fecha_registro: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    direcciones: Mapped[list["Direccion"]] = relationship(
        back_populates="usuario", cascade="all, delete-orphan", passive_deletes=True
    )
    carrito: Mapped["Carrito | None"] = relationship(
        back_populates="usuario", cascade="all, delete-orphan", passive_deletes=True
    )
    deseos: Mapped[list["Deseo"]] = relationship(
        back_populates="usuario", cascade="all, delete-orphan", passive_deletes=True
    )
    resenas: Mapped[list["Resena"]] = relationship(
        back_populates="usuario", cascade="all, delete-orphan", passive_deletes=True
    )
    pedidos: Mapped[list["Pedido"]] = relationship(back_populates="usuario")


class Direccion(Base):
    __tablename__ = "direccion"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuario.id", ondelete="CASCADE"), index=True
    )
    alias: Mapped[str] = mapped_column(String(40))
    destinatario: Mapped[str] = mapped_column(String(120))
    calle: Mapped[str] = mapped_column(String(180))
    codigo_postal: Mapped[str] = mapped_column(String(10))
    ciudad: Mapped[str] = mapped_column(String(80))
    provincia: Mapped[str] = mapped_column(String(80))
    pais: Mapped[str] = mapped_column(String(60))
    telefono: Mapped[str] = mapped_column(String(20))
    predeterminada: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))

    usuario: Mapped["Usuario"] = relationship(back_populates="direcciones")
