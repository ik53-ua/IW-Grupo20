"""Modelos ORM de MODAHUB (21 entidades de practicas/docs/modelo-datos.puml).

Importar este paquete registra todas las tablas en ``Base.metadata``,
que es lo que usa Alembic para autogenerar migraciones.
"""

from app.db.base import Base
from app.models.api_key import ApiKey, ApiKeyCategoria
from app.models.catalogo import (
    Categoria,
    Color,
    FotoProducto,
    Genero,
    Marca,
    Material,
    Producto,
    Talla,
    Variante,
)
from app.models.cliente import Carrito, Deseo, LineaCarrito, Resena
from app.models.enums import EstadoPago, EstadoPedido, RolUsuario
from app.models.pedido import HistorialEstado, LineaPedido, Pago, Pedido
from app.models.token_revocado import TokenRevocado
from app.models.usuario import Direccion, Usuario

__all__ = [
    "Base",
    "ApiKey",
    "ApiKeyCategoria",
    "Carrito",
    "Categoria",
    "Color",
    "Deseo",
    "Direccion",
    "EstadoPago",
    "EstadoPedido",
    "FotoProducto",
    "Genero",
    "HistorialEstado",
    "LineaCarrito",
    "LineaPedido",
    "Marca",
    "Material",
    "Pago",
    "Pedido",
    "Producto",
    "Resena",
    "RolUsuario",
    "Talla",
    "TokenRevocado",
    "Usuario",
    "Variante",
]
