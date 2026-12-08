"""Tipos ENUM de PostgreSQL usados por los modelos."""

import enum

from sqlalchemy import Enum


class RolUsuario(str, enum.Enum):
    CLIENTE = "CLIENTE"
    ADMIN = "ADMIN"


class EstadoPedido(str, enum.Enum):
    PENDIENTE = "PENDIENTE"
    PAGADO = "PAGADO"
    EN_PROCESO = "EN_PROCESO"
    SERVIDO = "SERVIDO"
    CANCELADO = "CANCELADO"


class EstadoPago(str, enum.Enum):
    PENDIENTE = "PENDIENTE"
    ACEPTADO = "ACEPTADO"
    RECHAZADO = "RECHAZADO"


# Una única instancia por tipo: así PEDIDO e HISTORIAL_ESTADO comparten
# el mismo tipo `estado_pedido` en PostgreSQL.
rol_usuario_enum = Enum(RolUsuario, name="rol_usuario")
estado_pedido_enum = Enum(EstadoPedido, name="estado_pedido")
estado_pago_enum = Enum(EstadoPago, name="estado_pago")
