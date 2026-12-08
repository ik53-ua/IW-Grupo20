"""Pedidos, líneas de pedido, pagos TPVV e historial de estados."""

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import (
    EstadoPago,
    EstadoPedido,
    estado_pago_enum,
    estado_pedido_enum,
)

if TYPE_CHECKING:
    from app.models.catalogo import Variante
    from app.models.usuario import Direccion, Usuario


class Pedido(Base):
    __tablename__ = "pedido"
    __table_args__ = (
        CheckConstraint(
            "subtotal >= 0 AND gastos_envio >= 0 AND total >= 0",
            name="importes_no_negativos",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    referencia: Mapped[str] = mapped_column(String(30), unique=True)
    # Un usuario con pedidos no se puede borrar: se desactiva (USUARIO.activo).
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuario.id", ondelete="RESTRICT"), index=True
    )
    # Dirección de origen; el texto en direccion_envio queda como copia fija.
    direccion_id: Mapped[int | None] = mapped_column(
        ForeignKey("direccion.id", ondelete="SET NULL"), index=True
    )
    direccion_envio: Mapped[str] = mapped_column(Text)
    estado: Mapped[EstadoPedido] = mapped_column(
        estado_pedido_enum, server_default=EstadoPedido.PENDIENTE.value, index=True
    )
    subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    gastos_envio: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), server_default=text("0")
    )
    total: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    transportista: Mapped[str] = mapped_column(String(60))
    codigo_seguimiento: Mapped[str | None] = mapped_column(String(50))
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    usuario: Mapped["Usuario"] = relationship(back_populates="pedidos")
    direccion: Mapped["Direccion | None"] = relationship()
    lineas: Mapped[list["LineaPedido"]] = relationship(
        back_populates="pedido", cascade="all, delete-orphan", passive_deletes=True
    )
    pagos: Mapped[list["Pago"]] = relationship(
        back_populates="pedido", cascade="all, delete-orphan", passive_deletes=True
    )
    historial: Mapped[list["HistorialEstado"]] = relationship(
        back_populates="pedido",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="HistorialEstado.fecha",
    )


class LineaPedido(Base):
    __tablename__ = "linea_pedido"
    __table_args__ = (
        CheckConstraint("cantidad > 0", name="cantidad_positiva"),
        CheckConstraint("precio_unitario >= 0", name="precio_no_negativo"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(
        ForeignKey("pedido.id", ondelete="CASCADE"), index=True
    )
    # Una variante ya vendida no se puede borrar.
    variante_id: Mapped[int] = mapped_column(
        ForeignKey("variante.id", ondelete="RESTRICT"), index=True
    )
    cantidad: Mapped[int] = mapped_column(Integer)
    precio_unitario: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    pedido: Mapped["Pedido"] = relationship(back_populates="lineas")
    variante: Mapped["Variante"] = relationship()


class Pago(Base):
    __tablename__ = "pago"
    __table_args__ = (CheckConstraint("importe >= 0", name="importe_no_negativo"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(
        ForeignKey("pedido.id", ondelete="CASCADE"), index=True
    )
    referencia_tpvv: Mapped[str] = mapped_column(String(40), unique=True)
    importe: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    estado: Mapped[EstadoPago] = mapped_column(
        estado_pago_enum, server_default=EstadoPago.PENDIENTE.value
    )
    codigo_autorizacion: Mapped[str | None] = mapped_column(String(40))
    motivo_rechazo: Mapped[str | None] = mapped_column(String(160))
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    pedido: Mapped["Pedido"] = relationship(back_populates="pagos")


class HistorialEstado(Base):
    __tablename__ = "historial_estado"

    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(
        ForeignKey("pedido.id", ondelete="CASCADE"), index=True
    )
    admin_id: Mapped[int | None] = mapped_column(
        ForeignKey("usuario.id", ondelete="SET NULL"), index=True
    )
    estado_anterior: Mapped[EstadoPedido | None] = mapped_column(estado_pedido_enum)
    estado_nuevo: Mapped[EstadoPedido] = mapped_column(estado_pedido_enum)
    # Quién provocó el cambio: "CLIENTE", "ADMIN", "TPVV", "PAQUETERIA", "SISTEMA"...
    actor: Mapped[str] = mapped_column(String(50))
    detalle: Mapped[str | None] = mapped_column(Text)
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    pedido: Mapped["Pedido"] = relationship(back_populates="historial")
    admin: Mapped["Usuario | None"] = relationship()
