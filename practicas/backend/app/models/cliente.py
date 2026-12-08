"""Área de cliente: carrito persistente, lista de deseos y reseñas."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.catalogo import Producto, Variante
    from app.models.usuario import Usuario


class Carrito(Base):
    __tablename__ = "carrito"

    id: Mapped[int] = mapped_column(primary_key=True)
    # UNIQUE: cada usuario tiene como máximo un carrito (0..1).
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuario.id", ondelete="CASCADE"), unique=True
    )
    actualizado: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    usuario: Mapped["Usuario"] = relationship(back_populates="carrito")
    lineas: Mapped[list["LineaCarrito"]] = relationship(
        back_populates="carrito", cascade="all, delete-orphan", passive_deletes=True
    )


class LineaCarrito(Base):
    __tablename__ = "linea_carrito"
    __table_args__ = (
        UniqueConstraint("carrito_id", "variante_id"),
        CheckConstraint("cantidad > 0", name="cantidad_positiva"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    carrito_id: Mapped[int] = mapped_column(
        ForeignKey("carrito.id", ondelete="CASCADE")
    )
    variante_id: Mapped[int] = mapped_column(
        ForeignKey("variante.id", ondelete="CASCADE"), index=True
    )
    cantidad: Mapped[int] = mapped_column(Integer, server_default=text("1"))

    carrito: Mapped["Carrito"] = relationship(back_populates="lineas")
    variante: Mapped["Variante"] = relationship()


class Deseo(Base):
    __tablename__ = "deseo"
    __table_args__ = (UniqueConstraint("usuario_id", "producto_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuario.id", ondelete="CASCADE")
    )
    producto_id: Mapped[int] = mapped_column(
        ForeignKey("producto.id", ondelete="CASCADE"), index=True
    )
    # Variante preferida (opcional); si se borra, el deseo se conserva.
    variante_id: Mapped[int | None] = mapped_column(
        ForeignKey("variante.id", ondelete="SET NULL"), index=True
    )
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    usuario: Mapped["Usuario"] = relationship(back_populates="deseos")
    producto: Mapped["Producto"] = relationship()
    variante: Mapped["Variante | None"] = relationship()


class Resena(Base):
    __tablename__ = "resena"
    __table_args__ = (
        CheckConstraint("puntuacion BETWEEN 1 AND 5", name="puntuacion_rango"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuario.id", ondelete="CASCADE"), index=True
    )
    producto_id: Mapped[int] = mapped_column(
        ForeignKey("producto.id", ondelete="CASCADE"), index=True
    )
    puntuacion: Mapped[int] = mapped_column(Integer)
    comentario: Mapped[str] = mapped_column(Text)
    visible: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    usuario: Mapped["Usuario"] = relationship(back_populates="resenas")
    producto: Mapped["Producto"] = relationship()
