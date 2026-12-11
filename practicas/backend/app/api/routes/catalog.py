"""Endpoints públicos del catálogo para la portada (destacados y filtros rápidos)."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.session import get_db
from app.models.catalogo import (
    Color,
    FotoProducto,
    Genero,
    Marca,
    Material,
    Producto,
    Talla,
)
from app.schemas.catalog import (
    CategoriaResumen,
    ColorResumen,
    FeaturedProductOut,
    FeaturedProductsResponse,
    GeneroResumen,
    MarcaResumen,
    MaterialResumen,
    QuickFiltersResponse,
    TallaResumen,
)

router = APIRouter(prefix="/catalogo", tags=["Catálogo"])


def _resolve_main_photo(fotos: list[FotoProducto]) -> str | None:
    """Devuelve la URL de la foto principal o, en su defecto, la primera ordenada."""
    for foto in fotos:
        if foto.principal:
            return foto.url
    return fotos[0].url if fotos else None


@router.get(
    "/destacados",
    response_model=FeaturedProductsResponse,
    summary="Productos destacados de portada",
    description=(
        "Devuelve los productos activos marcados como destacados (`destacado = true`), "
        "ordenados por `orden_destacado` ascendente (nulos al final) y `id`."
    ),
)
async def list_featured_products(
    limit: int = Query(default=12, ge=1, le=50, description="Máximo de prendas a devolver"),
    db: AsyncSession = Depends(get_db),
) -> FeaturedProductsResponse:
    stmt = (
        select(Producto)
        .where(Producto.activo.is_(True), Producto.destacado.is_(True))
        .options(
            selectinload(Producto.genero),
            selectinload(Producto.categoria),
            selectinload(Producto.marca),
            selectinload(Producto.material),
            selectinload(Producto.fotos),
            selectinload(Producto.variantes),
        )
        .order_by(Producto.orden_destacado.asc().nulls_last(), Producto.id.asc())
        .limit(limit)
    )
    productos = list((await db.scalars(stmt)).all())

    items: list[FeaturedProductOut] = []
    for producto in productos:
        stock_total = sum(v.stock for v in producto.variantes)
        items.append(
            FeaturedProductOut(
                id=producto.id,
                referencia=producto.referencia,
                nombre=producto.nombre,
                descripcion_corta=producto.descripcion_corta,
                precio=producto.precio,
                iva_incluido=True,
                orden_destacado=producto.orden_destacado,
                foto_principal=_resolve_main_photo(producto.fotos),
                en_stock=stock_total > 0,
                stock_total=stock_total,
                genero=GeneroResumen.model_validate(producto.genero),
                categoria=CategoriaResumen.model_validate(producto.categoria),
                marca=MarcaResumen.model_validate(producto.marca),
                material=MaterialResumen.model_validate(producto.material),
            )
        )

    return FeaturedProductsResponse(items=items, total=len(items))


@router.get(
    "/filtros",
    response_model=QuickFiltersResponse,
    summary="Opciones para los filtros rápidos del buscador",
    description=(
        "Devuelve géneros, tallas, colores, marcas y materiales registrados en la base "
        "de datos para poblar los filtros rápidos de la portada y del catálogo."
    ),
)
async def list_quick_filters(
    db: AsyncSession = Depends(get_db),
) -> QuickFiltersResponse:
    generos = (await db.scalars(select(Genero).order_by(Genero.id.asc()))).all()
    tallas = (await db.scalars(select(Talla).order_by(Talla.orden.asc(), Talla.id.asc()))).all()
    colores = (await db.scalars(select(Color).order_by(Color.nombre.asc()))).all()
    marcas = (await db.scalars(select(Marca).order_by(Marca.nombre.asc()))).all()
    materiales = (await db.scalars(select(Material).order_by(Material.nombre.asc()))).all()

    return QuickFiltersResponse(
        generos=[GeneroResumen.model_validate(g) for g in generos],
        tallas=[TallaResumen.model_validate(t) for t in tallas],
        colores=[ColorResumen.model_validate(c) for c in colores],
        marcas=[MarcaResumen.model_validate(m) for m in marcas],
        materiales=[MaterialResumen.model_validate(m) for m in materiales],
    )
