"""Catálogo: tablas auxiliares, productos, fotos y variantes (talla × color)."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import CHAR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Genero(Base):
    __tablename__ = "genero"

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(15), unique=True)
    nombre: Mapped[str] = mapped_column(String(40), unique=True)


class Categoria(Base):
    __tablename__ = "categoria"

    id: Mapped[int] = mapped_column(primary_key=True)
    padre_id: Mapped[int | None] = mapped_column(
        ForeignKey("categoria.id", ondelete="RESTRICT"), index=True
    )
    nombre: Mapped[str] = mapped_column(String(80))
    slug: Mapped[str] = mapped_column(String(90), unique=True)

    padre: Mapped["Categoria | None"] = relationship(
        back_populates="hijas", remote_side="Categoria.id"
    )
    hijas: Mapped[list["Categoria"]] = relationship(back_populates="padre")


class Marca(Base):
    __tablename__ = "marca"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(80), unique=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True)


class Material(Base):
    __tablename__ = "material"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True)


class Color(Base):
    __tablename__ = "color"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), unique=True)
    codigo_hex: Mapped[str] = mapped_column(CHAR(7))


class Talla(Base):
    __tablename__ = "talla"

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo: Mapped[str] = mapped_column(String(10), unique=True)
    etiqueta: Mapped[str] = mapped_column(String(40))
    orden: Mapped[int] = mapped_column(Integer, server_default=text("0"))


class Producto(Base):
    __tablename__ = "producto"
    __table_args__ = (CheckConstraint("precio >= 0", name="precio_no_negativo"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    referencia: Mapped[str] = mapped_column(String(30), unique=True)
    genero_id: Mapped[int] = mapped_column(
        ForeignKey("genero.id", ondelete="RESTRICT"), index=True
    )
    categoria_id: Mapped[int] = mapped_column(
        ForeignKey("categoria.id", ondelete="RESTRICT"), index=True
    )
    marca_id: Mapped[int] = mapped_column(
        ForeignKey("marca.id", ondelete="RESTRICT"), index=True
    )
    material_id: Mapped[int] = mapped_column(
        ForeignKey("material.id", ondelete="RESTRICT"), index=True
    )
    nombre: Mapped[str] = mapped_column(String(150))
    descripcion_corta: Mapped[str] = mapped_column(String(255))
    descripcion_larga: Mapped[str] = mapped_column(Text)
    precio: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    destacado: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    orden_destacado: Mapped[int | None] = mapped_column(Integer)
    activo: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    fecha_alta: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    genero: Mapped["Genero"] = relationship()
    categoria: Mapped["Categoria"] = relationship()
    marca: Mapped["Marca"] = relationship()
    material: Mapped["Material"] = relationship()
    fotos: Mapped[list["FotoProducto"]] = relationship(
        back_populates="producto",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="FotoProducto.orden",
    )
    variantes: Mapped[list["Variante"]] = relationship(
        back_populates="producto", cascade="all, delete-orphan", passive_deletes=True
    )


class FotoProducto(Base):
    __tablename__ = "foto_producto"

    id: Mapped[int] = mapped_column(primary_key=True)
    producto_id: Mapped[int] = mapped_column(
        ForeignKey("producto.id", ondelete="CASCADE"), index=True
    )
    url: Mapped[str] = mapped_column(String(255))
    principal: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    orden: Mapped[int] = mapped_column(Integer, server_default=text("0"))

    producto: Mapped["Producto"] = relationship(back_populates="fotos")


class Variante(Base):
    __tablename__ = "variante"
    __table_args__ = (
        UniqueConstraint("producto_id", "color_id", "talla_id"),
        CheckConstraint("stock >= 0", name="stock_no_negativo"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    producto_id: Mapped[int] = mapped_column(
        ForeignKey("producto.id", ondelete="CASCADE")
    )
    color_id: Mapped[int] = mapped_column(
        ForeignKey("color.id", ondelete="RESTRICT"), index=True
    )
    talla_id: Mapped[int] = mapped_column(
        ForeignKey("talla.id", ondelete="RESTRICT"), index=True
    )
    sku: Mapped[str] = mapped_column(String(40), unique=True)
    stock: Mapped[int] = mapped_column(Integer, server_default=text("0"))

    producto: Mapped["Producto"] = relationship(back_populates="variantes")
    color: Mapped["Color"] = relationship()
    talla: Mapped["Talla"] = relationship()
