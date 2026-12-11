"""Esquemas del catálogo público."""

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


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


class CategoriaFiltro(CategoriaResumen):
    padre_id: int | None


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


class ProductCardOut(BaseModel):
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
    items: list[ProductCardOut]
    total: int


class QuickFiltersResponse(BaseModel):
    """Valores disponibles en BD para los filtros rápidos del buscador."""

    generos: list[GeneroResumen]
    tallas: list[TallaResumen]
    colores: list[ColorResumen]
    marcas: list[MarcaResumen]
    materiales: list[MaterialResumen]
    categorias: list[CategoriaFiltro]
    precio_maximo: Decimal


class ProductFilters(BaseModel):
    q: str = Field(default="", max_length=120)
    genero: Literal["HOMBRE", "MUJER", "NINOS", "NINAS"] | None = None
    categoria: list[str] = Field(default_factory=list, max_length=50)
    marca: list[str] = Field(default_factory=list, max_length=50)
    talla: list[str] = Field(default_factory=list, max_length=50)
    color: list[str] = Field(default_factory=list, max_length=50)
    material: list[str] = Field(default_factory=list, max_length=50)
    min_price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    max_price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    sort: Literal["newest", "price_asc", "price_desc", "name_asc"] = "newest"
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=12, ge=1, le=50)
    sugerir: bool = True
    facetas: bool = False

    @model_validator(mode="after")
    def validar_rango(self) -> "ProductFilters":
        if self.min_price is not None and self.max_price is not None:
            if self.min_price > self.max_price:
                raise ValueError("El precio mínimo no puede superar al máximo.")
        return self


class SearchSuggestion(BaseModel):
    q: str
    total: int


class CatalogFacetCounts(BaseModel):
    categorias: dict[int, int]
    marcas: dict[int, int]


class ProductsResponse(BaseModel):
    items: list[ProductCardOut]
    page: int
    limit: int
    total: int
    total_pages: int
    suggestion: SearchSuggestion | None = None
    facet_counts: CatalogFacetCounts | None = None
