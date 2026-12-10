"""Carga el catálogo y las credenciales de prueba de MODAHUB."""

import asyncio
from decimal import Decimal
from hashlib import sha256
from typing import TypeVar

from argon2 import PasswordHasher
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import AsyncSessionLocal, engine
from app.models import (
    ApiKey,
    ApiKeyCategoria,
    Base,
    Categoria,
    Color,
    FotoProducto,
    Genero,
    Marca,
    Material,
    Producto,
    RolUsuario,
    Talla,
    Usuario,
    Variante,
)

SANDBOX_KEY = "mh_test_iw2026_g20_sandbox"
DEMO_PASSWORD = "ModahubDemo2026!"

GENEROS = {
    "HOMBRE": "Hombre",
    "MUJER": "Mujer",
    "NINOS": "Niños",
    "NINAS": "Niñas",
}

# El padre de cada subcategoría va antes que sus hijas.
CATEGORIAS = (
    ("ropa-de-abrigo", "Ropa de abrigo", None),
    ("chaquetas-y-cazadoras", "Chaquetas y cazadoras", "ropa-de-abrigo"),
    ("partes-de-arriba", "Partes de arriba", None),
    ("camisas", "Camisas", "partes-de-arriba"),
    ("sudaderas", "Sudaderas", "partes-de-arriba"),
    ("vestidos-y-monos", "Vestidos y monos", None),
    ("vestidos", "Vestidos", "vestidos-y-monos"),
)

MARCAS = {"costa-norte": "Costa Norte", "brisa": "Brisa", "paso-corto": "Paso Corto"}
MATERIALES = ("Denim de algodón", "Lino natural", "Algodón orgánico", "Felpa de algodón")
COLORES = {
    "IND": ("Azul índigo", "#263F60"),
    "CRU": ("Crudo", "#F0E8D8"),
    "SAL": ("Verde salvia", "#87967F"),
    "ROS": ("Rosa empolvado", "#B8757C"),
    "NEG": ("Negro", "#242428"),
    "MAR": ("Azul marino", "#24334E"),
}
TALLAS = ("XS", "S", "M", "L", "XL", "104", "116", "128", "140")

PRENDAS = (
    {
        "referencia": "DEMO-CHA-001",
        "genero": "HOMBRE",
        "categoria": "chaquetas-y-cazadoras",
        "marca": "costa-norte",
        "material": "Denim de algodón",
        "nombre": "Cazadora vaquera Cabo",
        "descripcion_corta": "Cazadora de corte recto con botones metálicos.",
        "descripcion_larga": (
            "Denim de algodón de peso medio con bolsillos de solapa en el pecho "
            "y puños abotonados. Deja espacio para llevar un jersey fino debajo."
        ),
        "precio": Decimal("59.90"),
        "orden_destacado": 1,
        "fotos": ("cazadora-cabo.jpg", "cazadora-cabo-detalle.jpg"),
        "variantes": (("IND", "S", 6), ("IND", "M", 12), ("IND", "L", 4), ("NEG", "M", 0)),
    },
    {
        "referencia": "DEMO-CAM-001",
        "genero": "MUJER",
        "categoria": "camisas",
        "marca": "brisa",
        "material": "Lino natural",
        "nombre": "Camisa de lino Altea",
        "descripcion_corta": "Camisa holgada de lino con bolsillo en el pecho.",
        "descripcion_larga": (
            "Tejido ligero de lino natural, manga larga y bajo curvado. "
            "La botonadura frontal permite llevarla abierta como sobrecamisa."
        ),
        "precio": Decimal("39.95"),
        "orden_destacado": 2,
        "fotos": ("camisa-altea.jpg",),
        "variantes": (("CRU", "XS", 4), ("CRU", "S", 10), ("CRU", "M", 8), ("CRU", "L", 2)),
    },
    {
        "referencia": "DEMO-SUD-001",
        "genero": "NINOS",
        "categoria": "sudaderas",
        "marca": "paso-corto",
        "material": "Felpa de algodón",
        "nombre": "Sudadera infantil Sierra",
        "descripcion_corta": "Sudadera de felpa suave con bolsillo canguro.",
        "descripcion_larga": (
            "Capucha sin cordones, interior de felpa y puños elásticos. "
            "El patrón holgado facilita el movimiento durante el juego."
        ),
        "precio": Decimal("24.90"),
        "orden_destacado": None,
        "fotos": ("sudadera-sierra.jpg",),
        "variantes": (("SAL", "104", 5), ("SAL", "116", 9), ("SAL", "128", 0), ("MAR", "116", 7)),
    },
    {
        "referencia": "DEMO-VES-001",
        "genero": "NINAS",
        "categoria": "vestidos",
        "marca": "paso-corto",
        "material": "Algodón orgánico",
        "nombre": "Vestido infantil Duna",
        "descripcion_corta": "Vestido de algodón con falda fruncida y manga corta.",
        "descripcion_larga": (
            "Punto de algodón orgánico con cuello redondo y costura fruncida "
            "en la cintura. Su falda amplia está pensada para el uso diario."
        ),
        "precio": Decimal("29.90"),
        "orden_destacado": 3,
        "fotos": ("vestido-duna.jpg",),
        "variantes": (("ROS", "104", 6), ("ROS", "116", 11), ("ROS", "128", 3), ("ROS", "140", 2)),
    },
)

Modelo = TypeVar("Modelo", bound=Base)


async def insertar_si_falta(
    session: AsyncSession, modelo: type[Modelo], valores: dict, **identidad
) -> Modelo:
    """Conserva las ediciones locales y devuelve la fila para resolver sus FK."""
    fila = await session.scalar(select(modelo).filter_by(**identidad))
    if fila is None:
        fila = modelo(**identidad, **valores)
        session.add(fila)
        await session.flush()
    return fila


async def cargar_catalogo(session: AsyncSession) -> dict[str, int]:
    generos = {
        codigo: (await insertar_si_falta(session, Genero, {"nombre": nombre}, codigo=codigo)).id
        for codigo, nombre in GENEROS.items()
    }

    categorias: dict[str, int] = {}
    for slug, nombre, padre in CATEGORIAS:
        padre_id = categorias[padre] if padre is not None else None
        categoria = await insertar_si_falta(
            session, Categoria, {"nombre": nombre, "padre_id": padre_id}, slug=slug
        )
        categorias[slug] = categoria.id

    marcas = {
        slug: (await insertar_si_falta(session, Marca, {"nombre": nombre}, slug=slug)).id
        for slug, nombre in MARCAS.items()
    }
    materiales = {
        nombre: (await insertar_si_falta(session, Material, {}, nombre=nombre)).id
        for nombre in MATERIALES
    }
    colores = {
        codigo: (await insertar_si_falta(session, Color, {"codigo_hex": hex_color}, nombre=nombre)).id
        for codigo, (nombre, hex_color) in COLORES.items()
    }
    tallas = {}
    for orden, codigo in enumerate(TALLAS, start=1):
        etiqueta = f"{codigo} cm" if codigo.isdecimal() else codigo
        talla = await insertar_si_falta(
            session, Talla, {"etiqueta": etiqueta, "orden": orden}, codigo=codigo
        )
        tallas[codigo] = talla.id

    for prenda in PRENDAS:
        producto = await insertar_si_falta(
            session,
            Producto,
            {
                "genero_id": generos[prenda["genero"]],
                "categoria_id": categorias[prenda["categoria"]],
                "marca_id": marcas[prenda["marca"]],
                "material_id": materiales[prenda["material"]],
                "nombre": prenda["nombre"],
                "descripcion_corta": prenda["descripcion_corta"],
                "descripcion_larga": prenda["descripcion_larga"],
                "precio": prenda["precio"],
                "destacado": prenda["orden_destacado"] is not None,
                "orden_destacado": prenda["orden_destacado"],
            },
            referencia=prenda["referencia"],
        )
        foto_principal = await session.scalar(
            select(FotoProducto.id).filter_by(producto_id=producto.id, principal=True).limit(1)
        )
        for orden, archivo in enumerate(prenda["fotos"], start=1):
            await insertar_si_falta(
                session,
                FotoProducto,
                {"principal": orden == 1 and foto_principal is None, "orden": orden},
                producto_id=producto.id,
                url=f"/seed/catalogo/{archivo}",
            )
        for color, talla, stock in prenda["variantes"]:
            await insertar_si_falta(
                session,
                Variante,
                {"sku": f"{producto.referencia}-{color}-{talla}", "stock": stock},
                producto_id=producto.id,
                color_id=colores[color],
                talla_id=tallas[talla],
            )

    return categorias


async def cargar_usuario(
    session: AsyncSession,
    email: str,
    nombre: str,
    apellidos: str | None,
    rol: RolUsuario,
) -> Usuario:
    usuario = await session.scalar(select(Usuario).filter_by(email=email))
    if usuario is None:
        usuario = Usuario(
            email=email,
            nombre=nombre,
            apellidos=apellidos,
            rol=rol,
            password_hash=PasswordHasher().hash(DEMO_PASSWORD),
        )
        session.add(usuario)
        await session.flush()
    return usuario


async def cargar_accesos(session: AsyncSession, categorias: dict[str, int]) -> None:
    admin = await cargar_usuario(
        session, "admin@modahub.test", "Administración", None, RolUsuario.ADMIN
    )
    if admin.rol != RolUsuario.ADMIN:
        raise ValueError(f"La cuenta de prueba {admin.email} debe tener el rol ADMIN.")

    await cargar_usuario(session, "lucia@modahub.test", "Lucía", "Navarro Soler", RolUsuario.CLIENTE)
    await cargar_usuario(session, "marcos@modahub.test", "Marcos", "Vidal Martín", RolUsuario.CLIENTE)

    key = await insertar_si_falta(
        session,
        ApiKey,
        {
            "admin_id": admin.id,
            "nombre_cliente": "Sandbox Prácticas IW 2026-27",
            "prefijo": SANDBOX_KEY[:12],
            "limite_minuto": 30,
        },
        clave_hash=sha256(SANDBOX_KEY.encode("utf-8")).hexdigest(),
    )
    for slug in ("chaquetas-y-cazadoras", "camisas"):
        await insertar_si_falta(
            session, ApiKeyCategoria, {}, api_key_id=key.id, categoria_id=categorias[slug]
        )


async def main() -> None:
    if settings.environment.strip().lower() not in {"development", "test", "testing"}:
        raise SystemExit("Los seeds solo se pueden ejecutar en desarrollo o pruebas.")

    try:
        async with AsyncSessionLocal.begin() as session:
            # Serializa ejecuciones del seed: foto_producto no tiene UNIQUE en producto + URL.
            await session.execute(text("SELECT pg_advisory_xact_lock(202620, 8)"))
            categorias = await cargar_catalogo(session)
            await cargar_accesos(session, categorias)
    finally:
        await engine.dispose()
    print("Datos de desarrollo y pruebas disponibles en PostgreSQL.")


if __name__ == "__main__":
    asyncio.run(main())
