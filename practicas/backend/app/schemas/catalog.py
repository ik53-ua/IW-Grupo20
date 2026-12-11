"""Esquemas Pydantic para la portada y filtros rápidos del catálogo público."""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class GeneroResumen(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    codigo: str
    nombre: str


class CategoriaResumen(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    slug: str


class MarcaResumen(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    slug: str


class MaterialResumen(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str


class ColorResumen(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    codigo_hex: str


class TallaResumen(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    codigo: str
    etiqueta: str
    orden: int


class FeaturedProductOut(BaseModel):
    """Tarjeta de producto destacado devuelta en la portada."""

    id: int
    referencia: str
    nombre: str
    descripcion_corta: str
    precio: Decimal
    iva_incluido: bool = True
    orden_destacado: int | None
    foto_principal: str | None
    en_stock: bool
    stock_total: int
    genero: GeneroResumen
    categoria: CategoriaResumen
    marca: MarcaResumen
    material: MaterialResumen


class FeaturedProductsResponse(BaseModel):
    items: list[FeaturedProductOut]
    total: int


class QuickFiltersResponse(BaseModel):
    """Valores disponibles en BD para los filtros rápidos del buscador."""

    generos: list[GeneroResumen]
    tallas: list[TallaResumen]
    colores: list[ColorResumen]
    marcas: list[MarcaResumen]
    materiales: list[MaterialResumen]
