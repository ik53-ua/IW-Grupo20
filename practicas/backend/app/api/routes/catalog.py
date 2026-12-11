"""Endpoints del catálogo público."""

import re
from difflib import SequenceMatcher
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import InstrumentedAttribute, selectinload
from sqlalchemy.sql.elements import ColumnElement

from app.db.session import get_db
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
from app.schemas.catalog import (
    CatalogFacetCounts,
    CategoriaFiltro,
    CategoriaResumen,
    ColorResumen,
    FeaturedProductsResponse,
    GeneroResumen,
    MarcaResumen,
    MaterialResumen,
    ProductCardOut,
    ProductFilters,
    ProductsResponse,
    QuickFiltersResponse,
    SearchSuggestion,
    TallaResumen,
)

router = APIRouter(tags=["Catálogo"])

PRODUCT_CARD_RELATIONS = (
    selectinload(Producto.genero),
    selectinload(Producto.categoria),
    selectinload(Producto.marca),
    selectinload(Producto.material),
    selectinload(Producto.fotos),
    selectinload(Producto.variantes),
)
ORDER_BY = {
    "newest": Producto.fecha_alta.desc(),
    "price_asc": Producto.precio.asc(),
    "price_desc": Producto.precio.desc(),
    "name_asc": func.lower(Producto.nombre).asc(),
}
ACCENTS = "áéíóúüñàèìòùâêîôûäëïöÿ"
LETTERS = "aeiouunaeiouaeiouaeioy"
NORMALIZE_ACCENTS = str.maketrans(ACCENTS, LETTERS)
SPANISH_SOUNDS = str.maketrans({"v": "b", "q": "c", "k": "c"})


def _resolve_main_photo(fotos: list[FotoProducto]) -> str | None:
    """Devuelve la URL de la foto principal o, en su defecto, la primera ordenada."""
    for foto in fotos:
        if foto.principal:
            return foto.url
    return fotos[0].url if fotos else None


def _product_card(producto: Producto) -> ProductCardOut:
    stock_total = sum(variante.stock for variante in producto.variantes)
    return ProductCardOut(
        id=producto.id,
        referencia=producto.referencia,
        nombre=producto.nombre,
        descripcion_corta=producto.descripcion_corta,
        precio=producto.precio,
        orden_destacado=producto.orden_destacado,
        foto_principal=_resolve_main_photo(producto.fotos),
        en_stock=stock_total > 0,
        stock_total=stock_total,
        genero=GeneroResumen.model_validate(producto.genero),
        categoria=CategoriaResumen.model_validate(producto.categoria),
        marca=MarcaResumen.model_validate(producto.marca),
        material=MaterialResumen.model_validate(producto.material),
    )


@router.get(
    "/catalogo/destacados",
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
        .options(*PRODUCT_CARD_RELATIONS)
        .order_by(Producto.orden_destacado.asc().nulls_last(), Producto.id.asc())
        .limit(limit)
    )
    items = [_product_card(producto) for producto in await db.scalars(stmt)]
    return FeaturedProductsResponse(items=items, total=len(items))


@router.get(
    "/catalogo/filtros",
    response_model=QuickFiltersResponse,
    summary="Opciones para los filtros rápidos del buscador",
    description=(
        "Devuelve los atributos del catálogo, el árbol de categorías y el precio máximo "
        "de las prendas activas para poblar los filtros."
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
    categorias = (await db.scalars(select(Categoria).order_by(Categoria.nombre, Categoria.id))).all()
    precio_maximo = await db.scalar(select(func.max(Producto.precio)).where(Producto.activo.is_(True)))

    return QuickFiltersResponse(
        generos=[GeneroResumen.model_validate(g) for g in generos],
        tallas=[TallaResumen.model_validate(t) for t in tallas],
        colores=[ColorResumen.model_validate(c) for c in colores],
        marcas=[MarcaResumen.model_validate(m) for m in marcas],
        materiales=[MaterialResumen.model_validate(m) for m in materiales],
        categorias=[CategoriaFiltro.model_validate(c) for c in categorias],
        precio_maximo=precio_maximo or 0,
    )


def _catalog_conditions(filters: ProductFilters) -> list[ColumnElement[bool]]:
    conditions = [Producto.activo.is_(True)]
    if filters.genero:
        conditions.append(Producto.genero.has(Genero.codigo == filters.genero))
    if filters.categoria:
        descendants = (
            select(Categoria.id).where(Categoria.slug.in_(filters.categoria))
            .cte("categorias_seleccionadas", recursive=True)
        )
        descendants = descendants.union(
            select(Categoria.id).join(descendants, Categoria.padre_id == descendants.c.id)
        )
        conditions.append(Producto.categoria_id.in_(select(descendants.c.id)))
    if filters.marca:
        conditions.append(Producto.marca.has(Marca.slug.in_(filters.marca)))
    if filters.material:
        conditions.append(Producto.material.has(Material.nombre.in_(filters.material)))
    if filters.min_price is not None:
        conditions.append(Producto.precio >= filters.min_price)
    if filters.max_price is not None:
        conditions.append(Producto.precio <= filters.max_price)

    variant_conditions = []
    if filters.talla:
        variant_conditions.append(Variante.talla.has(Talla.codigo.in_(filters.talla)))
    if filters.color:
        variant_conditions.append(Variante.color.has(Color.nombre.in_(filters.color)))
    if variant_conditions:
        conditions.append(Producto.variantes.any(and_(*variant_conditions)))
    return conditions


def _search_tokens(query: str) -> list[str]:
    normalized = query.lower().translate(NORMALIZE_ACCENTS)
    return [token.lstrip("#") for token in normalized.split() if token.lstrip("#")]


def _search_conditions(tokens: list[str]) -> list[ColumnElement[bool]]:
    name = func.translate(func.lower(Producto.nombre), ACCENTS, LETTERS)
    reference = func.translate(func.lower(Producto.referencia), ACCENTS, LETTERS)
    brand = func.translate(func.lower(Marca.nombre), ACCENTS, LETTERS)
    material = func.translate(func.lower(Material.nombre), ACCENTS, LETTERS)
    return [
        or_(
            name.contains(token, autoescape=True),
            reference.contains(token, autoescape=True),
            Producto.marca.has(brand.contains(token, autoescape=True)),
            Producto.material.has(material.contains(token, autoescape=True)),
        )
        for token in tokens
    ]


def _phonetic(word: str) -> str:
    return word.replace("qu", "q").translate(SPANISH_SOUNDS)


async def _suggest_search(
    db: AsyncSession, conditions: list[ColumnElement[bool]], tokens: list[str]
) -> SearchSuggestion | None:
    rows = await db.execute(
        select(Producto.nombre, Marca.nombre, Material.nombre)
        .join(Producto.marca).join(Producto.material)
        .where(*conditions).distinct()
    )
    vocabulary = {
        word for row in rows for value in row
        for word in re.findall(r"[a-z]+", value.lower().translate(NORMALIZE_ACCENTS))
    }
    candidates = sorted(word for word in vocabulary if len(word) >= 3)
    corrected = []
    for token in tokens:
        if token in vocabulary or not token.isalpha() or len(token) < 3 or not candidates:
            corrected.append(token)
            continue
        source = _phonetic(token)

        def similarity(candidate: str) -> float:
            return SequenceMatcher(None, source, _phonetic(candidate)).ratio()

        closest = max(candidates, key=similarity)
        corrected.append(closest if similarity(closest) >= 0.75 else token)

    if corrected == tokens:
        return None

    total = await db.scalar(
        select(func.count()).select_from(Producto).where(*conditions, *_search_conditions(corrected))
    )
    return SearchSuggestion(q=" ".join(corrected), total=total) if total else None


async def _facet_counts(
    db: AsyncSession,
    column: InstrumentedAttribute[int],
    filters: ProductFilters,
    search_conditions: list[ColumnElement[bool]],
) -> dict[int, int]:
    rows = await db.execute(
        select(column, func.count()).where(*_catalog_conditions(filters), *search_conditions)
        .group_by(column)
    )
    return {key: count for key, count in rows}


@router.get("/products", response_model=ProductsResponse, summary="Consulta del catálogo público")
async def list_products(
    filters: Annotated[ProductFilters, Query()],
    db: AsyncSession = Depends(get_db),
) -> ProductsResponse:
    conditions = _catalog_conditions(filters)
    tokens = _search_tokens(filters.q)
    search_conditions = _search_conditions(tokens)
    matching = [*conditions, *search_conditions]
    total = await db.scalar(select(func.count()).select_from(Producto).where(*matching)) or 0
    total_pages = (total + filters.limit - 1) // filters.limit
    items = []
    suggestion = None
    if filters.page <= total_pages:
        stmt = (
            select(Producto).where(*matching).options(*PRODUCT_CARD_RELATIONS)
            .order_by(ORDER_BY[filters.sort], Producto.id.asc())
            .offset((filters.page - 1) * filters.limit).limit(filters.limit)
        )
        items = [_product_card(producto) for producto in await db.scalars(stmt)]
    elif not total and tokens and filters.sugerir:
        suggestion = await _suggest_search(db, conditions, tokens)

    facet_counts = None
    if filters.facetas:
        # Cada recuento conserva el resto de filtros para mostrar alternativas de su grupo.
        facet_counts = CatalogFacetCounts(
            categorias=await _facet_counts(
                db, Producto.categoria_id, filters.model_copy(update={"categoria": []}), search_conditions
            ),
            marcas=await _facet_counts(
                db, Producto.marca_id, filters.model_copy(update={"marca": []}), search_conditions
            ),
        )

    return ProductsResponse(
        items=items, page=filters.page, limit=filters.limit,
        total=total, total_pages=total_pages, suggestion=suggestion, facet_counts=facet_counts,
    )
