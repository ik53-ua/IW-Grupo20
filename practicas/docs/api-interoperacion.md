# Documentación de la API REST de Interoperación — MODAHUB

**Ingeniería Web · Curso 2026-27 · Práctica de la Segunda Parte (Ejercicio 3)**  
**Departamento de Lenguajes y Sistemas Informáticos · Universidad de Alicante**

---

## 1. Identificación del proyecto y grupo de prácticas

| Campo | Valor |
| :--- | :--- |
| **Asignatura** | Ingeniería Web — Práctica de la segunda parte (Curso 2026-27) |
| **Grupo de prácticas** | **Grupo 20** (`IW-Grupo20`) |
| **Proyecto** | **MODAHUB** — Tienda en línea de prendas de vestir |
| **Integrantes del equipo** | Iván Khomutov Vishnevsky · Alejandro García Calomarde · Salvador Pardo Saiz · Yangfeng Liu |
| **Tecnologías** | Backend: **FastAPI** (Python) · Frontend: **Vue** · Base de datos: **PostgreSQL** |
| **Repositorio** | https://github.com/ik53-ua/IW-Grupo20 |

### Datos de contacto para soporte e interoperación

Para cualquier duda técnica, solicitud de credenciales de producción o resolución de incidencias durante la integración con otros proyectos de la asignatura:

| Dato | Responsable de contacto |
| :--- | :--- |
| **Nombre** | Iván Khomutov Vishnevsky |
| **Correo electrónico** | `ik53@alu.ua.es` |
| **Teléfono** | `+34 600 000 000` *(actualizar con teléfono de contacto antes de publicar en Moodle)* |

---

## 2. Explicación general de la API y finalidad de los servicios

**MODAHUB** es una tienda en línea de prendas de vestir sin tienda física cuyo catálogo se organiza por géneros (*Hombre*, *Mujer*, *Niños* y *Niñas*), categorías jerárquicas y atributos maestros (*marcas*, *tallas*, *colores* y *materiales*).

Con el fin de interoperar con el resto de sistemas desarrollados en la asignatura, MODAHUB expone una **API REST de sindicación de catálogo en formato JSON** orientada a **lectura (`GET`)**. Su finalidad es permitir que otros sitios web externos muestren en sus propias páginas categorías, escaparates de productos destacados o selecciones filtradas de prendas en tiempo real, enlazando cada artículo con su ficha pública de compra en MODAHUB:

- **Webs de gimnasios o centros deportivos**: mostrar ropa técnica, sudaderas o equipamiento deportivo disponible filtrando por categoría o marca (p. ej., *Nike*).
- **Webs de hoteles o alojamientos turísticos**: recomendar prendas de abrigo o temporada según el destino con precios y disponibilidad actualizados.
- **Webs de clínicas o centros de bienestar**: recomendar prendas confeccionadas en tejidos específicos (p. ej., *Algodón Orgánico 100%* o *Lino Natural*).
- **Portales agregadores y escaparates afiliados**: sincronizar el árbol completo de categorías y el catálogo paginado de productos.

### Servicios ofrecidos

| Servicio | Ruta relativa | Finalidad principal |
| :--- | :--- | :--- |
| **Estado y verificación** | `GET /status` | Comprobar la disponibilidad del servicio, versión de la API y validez/cuota de la clave de API. |
| **Árbol de categorías y géneros** | `GET /catalog/categories` | Obtener los géneros del catálogo y la jerarquía arbórea de categorías y subcategorías activas. |
| **Listado y búsqueda de productos** | `GET /catalog/products` | Consultar y filtrar prendas activas con soporte de búsqueda, rango de precio, atributos, destacados, ordenación y paginación. |
| **Detalle completo de prenda** | `GET /catalog/products/{identifier}` | Obtener la ficha detallada de una prenda por ID o referencia, incluyendo galería de fotos, variantes (talla × color), stock por SKU y reseñas moderadas. |
| **Atributos maestros (tablas auxiliares)** | `GET /catalog/attributes` | Consultar los valores válidos de géneros, marcas, tallas, colores (con código hexadecimal) y materiales para construir filtros dinámicos. |

---

## 3. URL base y convenciones técnicas

| Entorno | URL Base | Documentación interactiva (OpenAPI) |
| :--- | :--- | :--- |
| **Producción / Integración** | `https://api.modahub.es/api/v1/external` | `https://api.modahub.es/docs` |
| **Desarrollo local (FastAPI)** | `http://localhost:8000/api/v1/external` | `http://localhost:8000/docs` |

> **Nota sobre rutas**: Todas las rutas documentadas en la sección 5 son relativas a la **URL Base** anterior. Por ejemplo, la ruta `/catalog/products` corresponde a `https://api.modahub.es/api/v1/external/catalog/products`.

### Convenciones generales

- **Protocolo y formato**: HTTP/1.1 y HTTP/2 sobre **TLS (HTTPS)** en producción. Todas las respuestas se codifican en **JSON UTF-8** (`Content-Type: application/json; charset=utf-8`).
- **Precios y moneda**: Todos los importes numéricos se expresan en **euros (`EUR`) con IVA incluido (21 %)**, redondeados a 2 decimales (ej. `59.99`).
- **Fechas**: Formato estándar **ISO 8601** en UTC (`YYYY-MM-DDTHH:MM:SSZ`, ej. `2026-11-24T16:30:00Z`).
- **Visibilidad**: La API externa expone únicamente prendas marcadas como **activas** en el catálogo y comentarios de clientes **aprobados/visibles** por el administrador.

---

## 4. Autenticación e instrucciones para obtener credenciales

### 4.1. Forma de autenticación

Todos los endpoints del catálogo (`/catalog/*`) son de **acceso restringido** para sistemas externos autorizados. La autenticación se realiza mediante una **Clave de API (*API Key*)** enviada como **Bearer Token** en la cabecera estándar HTTP `Authorization`:

```http
Authorization: Bearer mh_live_9a87f2e1c3b4a5d6e7f8a9b0c1d2e3f4
Accept: application/json
```

- **Prefijos de clave**:
  - `mh_live_<32_hex>`: clave asignada a un proyecto/grupo externo concreto desde el Backoffice de administración.
  - `mh_test_<32_hex>`: clave de entorno de pruebas (*sandbox*) compartida para verificación inicial.
- **Límite de peticiones (*Rate Limiting*)**:
  - Claves `mh_live_`: hasta **120 peticiones por minuto** por clave.
  - Clave `mh_test_`: hasta **30 peticiones por minuto**.
  - Todas las respuestas incluyen las cabeceras informativas `X-RateLimit-Limit`, `X-RateLimit-Remaining` y `X-RateLimit-Reset`.
- **Seguridad**: La clave de API no debe exponerse en código JavaScript público del navegador; las peticiones desde otros proyectos deben realizarse desde su *backend* o servidor intermedio.

### 4.2. Instrucciones para obtener las credenciales de acceso

Los equipos de prácticas que deseen consumir la API de MODAHUB disponen de dos vías:

1. **Clave inmediata para pruebas iniciales de integración (*Sandbox*)**:  
   Para realizar pruebas rápidas de conectividad sin esperar tramitación, puede utilizarse directamente la siguiente clave de solo lectura:
   ```text
   mh_test_iw2026g20a1b2c3d4e5f60718293a4b5
   ```
2. **Solicitud de clave propia de grupo (`mh_live_...`)**:
   - **Paso 1**: Enviar un correo electrónico a `ik53@alu.ua.es` con el asunto `[IW-API] Solicitud API Key - Grupo XX` indicando:
     - Número de grupo de prácticas y nombre del proyecto consumidor (ej. *Grupo 08 — Clínica SaludPlus* o *Grupo 14 — Hotel Costa Blanca*).
     - Nombre y correo electrónico de un responsable técnico del grupo solicitante.
   - **Paso 2**: El administrador de MODAHUB registrará el sistema externo desde el **Backoffice → Interoperabilidad («Generar Nueva API Key»)** y responderá con la clave exclusiva `mh_live_...` asociada al grupo.
   - **Paso 3**: Verificar la clave realizando una llamada a `GET /status` con la cabecera `Authorization: Bearer <API_KEY>`. En caso de pérdida o compromiso de la clave, puede solicitarse su revocación y regeneración inmediata por el mismo canal.

---

## 5. Formato común de gestión de errores

Cuando una petición falla (códigos HTTP `4xx` o `5xx`), la API devuelve **siempre** un objeto JSON uniforme con la siguiente estructura para facilitar su tratamiento automático en los sistemas clientes:

```json
{
  "api_version": "1.0",
  "error": {
    "code": "INVALID_PARAMETER",
    "http_status": 400,
    "message": "El parámetro 'min_price' no puede ser mayor que 'max_price'.",
    "details": [
      {
        "field": "min_price",
        "issue": "Debe cumplir min_price <= max_price (recibido: min_price=120.0, max_price=50.0)"
      }
    ],
    "timestamp": "2026-11-24T17:15:00Z"
  }
}
```

### Catálogo global de códigos HTTP y códigos de error

| Código HTTP | `error.code` | Cuándo se produce | Cómo debe actuar el cliente |
| :---: | :--- | :--- | :--- |
| **400** | `INVALID_PARAMETER` | Algún parámetro de ruta o *query string* tiene formato incorrecto o está fuera del rango permitido. | Revisar `error.details` y corregir los parámetros antes de reintentar. |
| **401** | `MISSING_API_KEY` | No se ha enviado la cabecera `Authorization: Bearer <API_KEY>`. | Incluir la cabecera `Authorization` con formato `Bearer <clave>`. |
| **401** | `INVALID_API_KEY` | La clave enviada no existe o su formato es inválido. | Comprobar que la clave coincide exactamente con la emitida por MODAHUB. |
| **403** | `REVOKED_API_KEY` | La clave existe pero ha sido bloqueada o revocada desde el Backoffice. | Contactar con el equipo del Grupo 20 para solicitar una clave activa. |
| **404** | `RESOURCE_NOT_FOUND` | La ruta solicitada o el identificador/referencia de prenda no existe o no está activo en el catálogo. | Verificar el `id` o `reference` del producto; retirar enlaces obsoletos. |
| **405** | `METHOD_NOT_ALLOWED` | Se ha utilizado un verbo HTTP no soportado en la ruta (ej. `POST`, `PUT`, `DELETE` sobre el catálogo). | Utilizar exclusivamente los métodos indicados (cabecera `Allow` devuelta). |
| **429** | `RATE_LIMIT_EXCEEDED` | Se ha superado el límite de peticiones por minuto asignado a la clave. | Esperar los segundos indicados en la cabecera HTTP `Retry-After` y cachear respuestas. |
| **500** | `INTERNAL_SERVER_ERROR` | Error interno inesperado en el servidor o base de datos de MODAHUB. | Aplicar reintento con espera exponencial (*backoff*); si persiste, avisar al contacto. |

---

## 6. Especificación detallada de end-points

---

### 6.1. Estado del servicio y validación de credenciales

#### Breve descripción
Permite comprobar que el servicio de interoperación de MODAHUB se encuentra operativo, conocer la versión vigente de la API y, si se adjunta la cabecera `Authorization`, verificar la validez, titularidad y cuota restante de la clave de API del sistema externo.

#### Ruta
```text
/status
```
*(URL completa: `https://api.modahub.es/api/v1/external/status`)*

#### Métodos soportados y funcionalidad
- **`GET`**: Devuelve el estado operativo del servicio (`ok`), marca temporal del servidor y, si se incluye una clave de API válida, información sobre el cliente autenticado y su límite de peticiones. No soporta `POST`, `PUT`, `PATCH` ni `DELETE`.

#### Parámetros recibidos

| Nombre | Ubicación | Tipo | Obligatorio | Rango / Valores permitidos | Descripción |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `Authorization` | Header | `string` | Opcional | `^Bearer mh_(live\|test)_[a-f0-9]{32}$` (long. 47) | Si se omite, comprueba únicamente la salud pública del servicio (`authenticated: false`). Si se envía, valida la clave y devuelve su estado y cuota. |

#### Estructura de la petición y de la respuesta

- **Petición**: Sin cuerpo (*body*). Cabecera opcional `Authorization: Bearer <API_KEY>`.
- **Respuesta (`200 OK`)**:
  - `api_version` (`string`): Versión del contrato de la API (`"1.0"`).
  - `store` (`string`): Nombre comercial (`"MODAHUB Online"`).
  - `status` (`string`): Estado operativo (`"ok"` o `"degraded"`).
  - `authenticated` (`boolean`): Indica si se validó una clave de API en la petición.
  - `client` (`object | null`): Datos de la credencial (`name`, `key_prefix`, `rate_limit_per_minute`, `remaining_requests`), o `null` si no se envió cabecera.
  - `timestamp` (`string`, ISO 8601): Fecha y hora actual del servidor en UTC.

#### Gestión de errores

| Código HTTP | `error.code` | Cuándo se produce | Cómo se devuelve |
| :---: | :--- | :--- | :--- |
| **401** | `INVALID_API_KEY` | Se envió la cabecera `Authorization`, pero el formato del token o la clave no son válidos. | JSON de error estándar + cabecera `WWW-Authenticate: Bearer`. |
| **403** | `REVOKED_API_KEY` | Se envió una clave que figura como desactivada en el Backoffice. | JSON de error estándar indicando el bloqueo de la credencial. |
| **405** | `METHOD_NOT_ALLOWED` | Se invocó con un método distinto de `GET`. | JSON de error estándar + cabecera `Allow: GET`. |
| **500** | `INTERNAL_SERVER_ERROR` | Fallo de conexión con la base de datos PostgreSQL. | JSON de error estándar con código `500`. |

#### Ejemplo de uso

**Petición:**
```bash
curl -X GET "https://api.modahub.es/api/v1/external/status" \
  -H "Authorization: Bearer mh_test_iw2026g20a1b2c3d4e5f60718293a4b5" \
  -H "Accept: application/json"
```

**Respuesta (`HTTP/1.1 200 OK`):**
```json
{
  "api_version": "1.0",
  "store": "MODAHUB Online",
  "status": "ok",
  "authenticated": true,
  "client": {
    "name": "Sandbox Prácticas IW 2026-27",
    "key_prefix": "mh_test_iw20",
    "rate_limit_per_minute": 30,
    "remaining_requests": 29
  },
  "timestamp": "2026-11-24T17:20:10Z"
}
```

---

### 6.2. Árbol de géneros y categorías del catálogo

#### Breve descripción
Devuelve la clasificación comercial de MODAHUB: los géneros disponibles (*Hombre*, *Mujer*, *Niños*, *Niñas*) y la estructura jerárquica de categorías padre e hijas (p. ej. *Ropa de abrigo → Chaquetas y Cazadoras, Abrigos*), junto con el número de productos activos en cada una.

#### Ruta
```text
/catalog/categories
```
*(URL completa: `https://api.modahub.es/api/v1/external/catalog/categories`)*

#### Métodos soportados y funcionalidad
- **`GET`**: Consulta los géneros y las categorías de prendas en formato arbóreo (por defecto) o plano, permitiendo filtrar el recuento de prendas por género u ocultar categorías vacías. No soporta métodos de escritura.

#### Parámetros recibidos

| Nombre | Ubicación | Tipo | Obligatorio | Rango / Valores permitidos | Descripción |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `Authorization` | Header | `string` | **Sí** | `Bearer mh_(live\|test)_...` | Clave de API activa del sistema externo. |
| `gender` | Query | `string` | No | Enum: `HOMBRE`, `MUJER`, `NINOS`, `NINAS` | Si se especifica, filtra el recuento `product_count` de las categorías a las prendas activas de ese género. |
| `flat` | Query | `boolean` | No | `true` \| `false` (por defecto: `false`) | Si es `false`, devuelve las subcategorías anidadas en `children`. Si es `true`, devuelve una lista plana con `parent_id`. |
| `include_empty` | Query | `boolean` | No | `true` \| `false` (por defecto: `false`) | Si es `false`, omite categorías con `0` productos activos (ej. *Punto y Canalé* cuando aún no tiene stock publicado). |

#### Estructura de la petición y de la respuesta

- **Petición**: Sin cuerpo (*body*). Parámetros opcionales por *query string* y cabecera `Authorization` obligatoria.
- **Respuesta (`200 OK`)**:
  - `api_version` (`string`): `"1.0"`.
  - `store` (`string`): `"MODAHUB Online"`.
  - `genders` (`array<object>`): Lista de géneros con `code` (`string`), `name` (`string`), `slug` (`string`) y `product_count` (`integer >= 0`).
  - `categories` (`array<object>`): Lista de nodos de categoría con:
    - `id` (`integer`): Identificador único de categoría.
    - `name` (`string`): Nombre visible (ej. `"Ropa de abrigo"`).
    - `slug` (`string`): Identificador amigable para URL (ej. `"ropa-de-abrigo"`).
    - `parent_id` (`integer | null`): `null` en categorías raíz; ID de la categoría padre en subcategorías.
    - `product_count` (`integer >= 0`): Total de prendas activas en la categoría (incluye subcategorías en nodos raíz).
    - `children` (`array<object>`): Subcategorías hijas (presente cuando `flat=false`).

#### Gestión de errores

| Código HTTP | `error.code` | Cuándo se produce | Cómo se devuelve |
| :---: | :--- | :--- | :--- |
| **400** | `INVALID_PARAMETER` | `gender` no pertenece al conjunto `{HOMBRE, MUJER, NINOS, NINAS}` o `flat`/`include_empty` no son booleanos válidos. | JSON de error estándar detallando el campo inválido en `error.details`. |
| **401** | `MISSING_API_KEY` / `INVALID_API_KEY` | Falta la cabecera `Authorization` o la clave no es reconocida. | JSON de error estándar + cabecera `WWW-Authenticate: Bearer`. |
| **403** | `REVOKED_API_KEY` | Clave bloqueada por el administrador. | JSON de error estándar con estado `403`. |
| **429** | `RATE_LIMIT_EXCEEDED` | Superado el límite de peticiones por minuto. | JSON de error estándar + cabecera `Retry-After`. |

#### Ejemplo de uso

**Petición:**
```bash
curl -X GET "https://api.modahub.es/api/v1/external/catalog/categories?include_empty=false" \
  -H "Authorization: Bearer mh_live_9a87f2e1c3b4a5d6e7f8a9b0c1d2e3f4" \
  -H "Accept: application/json"
```

**Respuesta (`HTTP/1.1 200 OK`):**
```json
{
  "api_version": "1.0",
  "store": "MODAHUB Online",
  "genders": [
    { "code": "HOMBRE", "name": "Hombre", "slug": "hombre", "product_count": 42 },
    { "code": "MUJER", "name": "Mujer", "slug": "mujer", "product_count": 68 },
    { "code": "NINOS", "name": "Niños", "slug": "ninos", "product_count": 18 },
    { "code": "NINAS", "name": "Niñas", "slug": "ninas", "product_count": 21 }
  ],
  "categories": [
    {
      "id": 1,
      "name": "Ropa de abrigo",
      "slug": "ropa-de-abrigo",
      "parent_id": null,
      "product_count": 52,
      "children": [
        {
          "id": 2,
          "name": "Chaquetas y Cazadoras",
          "slug": "chaquetas-y-cazadoras",
          "parent_id": 1,
          "product_count": 28,
          "children": []
        },
        {
          "id": 3,
          "name": "Abrigos",
          "slug": "abrigos",
          "parent_id": 1,
          "product_count": 24,
          "children": []
        }
      ]
    },
    {
      "id": 4,
      "name": "Partes de arriba",
      "slug": "partes-de-arriba",
      "parent_id": null,
      "product_count": 61,
      "children": [
        {
          "id": 5,
          "name": "Sudaderas",
          "slug": "sudaderas",
          "parent_id": 4,
          "product_count": 19,
          "children": []
        }
      ]
    }
  ]
}
```

---

### 6.3. Listado, búsqueda y filtrado paginado de productos

#### Breve descripción
Endpoint principal de sindicación del catálogo de MODAHUB. Devuelve un listado paginado de prendas activas con sus datos comerciales, precio, disponibilidad, colores, tallas, material e imágenes, permitiendo combinar texto libre, filtros por atributos, escaparate de destacados y criterios de ordenación.

#### Ruta
```text
/catalog/products
```
*(URL completa: `https://api.modahub.es/api/v1/external/catalog/products`)*

#### Métodos soportados y funcionalidad
- **`GET`**: Busca, filtra, ordena y pagina las prendas activas del catálogo según los parámetros de consulta suministrados. Si se filtra por una categoría padre (ej. `category_id=1`, *Ropa de abrigo*), incluye automáticamente los productos de sus subcategorías hijas. No soporta métodos de escritura.

#### Parámetros recibidos

| Nombre | Ubicación | Tipo | Obligatorio | Rango / Valores permitidos | Descripción |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `Authorization` | Header | `string` | **Sí** | `Bearer mh_(live\|test)_...` | Clave de API activa del sistema externo. |
| `q` | Query | `string` | No | Longitud `1..100` caracteres | Texto de búsqueda por nombre, referencia (`HM-1024`), marca o descripción. |
| `gender` | Query | `string` | No | Enum: `HOMBRE`, `MUJER`, `NINOS`, `NINAS` | Filtra prendas asignadas al género indicado. |
| `category_id` | Query | `integer` | No | Entero `>= 1` | Identificador de categoría o subcategoría (obtenido en `/catalog/categories`). |
| `brand` | Query | `string` | No | Longitud `1..60` (ej. `Levi's`, `Zara`, `Nike`) | Filtra por nombre o `slug` de marca (insensible a mayúsculas). |
| `size` | Query | `string` | No | Longitud `1..15` (ej. `XS`, `S`, `M`, `L`, `XL`, `10A`) | Filtra prendas que dispongan de esa talla (con stock si `in_stock=true`). |
| `color` | Query | `string` | No | Longitud `1..40` (ej. `Índigo`, `Negro`) | Filtra prendas que tengan variantes en ese color. |
| `material` | Query | `string` | No | Longitud `1..80` (ej. `Algodón`, `Lana`) | Filtra por coincidencia en el material principal de confección. |
| `min_price` | Query | `number` | No | Decimal en `[0.00, 10000.00]` | Precio mínimo en euros (IVA incluido). Debe cumplir `min_price <= max_price`. |
| `max_price` | Query | `number` | No | Decimal en `[0.00, 10000.00]` | Precio máximo en euros (IVA incluido). Debe cumplir `max_price >= min_price`. |
| `in_stock` | Query | `boolean` | No | `true` \| `false` (por defecto: `true`) | Si es `true`, devuelve solo prendas con al menos 1 unidad disponible (`total_stock > 0`). |
| `featured` | Query | `boolean` | No | `true` \| `false` | Si es `true`, devuelve únicamente los productos destacados de portada en el orden fijado por el administrador. |
| `sort` | Query | `string` | No | Enum: `newest`, `price_asc`, `price_desc`, `name_asc` (defecto: `newest`) | Criterio de ordenación: novedad, precio ascendente/descendente o alfabético. |
| `page` | Query | `integer` | No | Entero `>= 1` (por defecto: `1`) | Número de página solicitada (base 1). |
| `limit` | Query | `integer` | No | Entero en `[1, 100]` (por defecto: `20`) | Cantidad máxima de productos devueltos por página. |

#### Estructura de la petición y de la respuesta

- **Petición**: Sin cuerpo (*body*). Filtros por *query string* y cabecera `Authorization` obligatoria.
- **Respuesta (`200 OK`)**:
  - `api_version` (`string`): `"1.0"`.
  - `store` (`string`): `"MODAHUB Online"`.
  - `total_items` (`integer >= 0`): Número total de prendas que cumplen los filtros aplicados.
  - `pagination` (`object`): Metadatos de paginación (`page`, `limit`, `total_pages`, `has_next`, `has_prev`).
  - `data` (`array<object>`): Lista de prendas (puede ser `[]` si ningún producto coincide con la búsqueda):
    - `id` (`integer`): ID único del producto.
    - `reference` (`string`): Referencia comercial única (ej. `"HM-1024"`).
    - `name` (`string`): Nombre de la prenda.
    - `short_description` (`string`): Resumen breve del tejido y confección.
    - `brand` (`string`): Marca comercial.
    - `gender` (`string`): Código de género (`HOMBRE`, `MUJER`, `NINOS`, `NINAS`).
    - `category` (`object`): `{ "id": integer, "name": string, "slug": string }`.
    - `price` (`number`): Precio unitario final con IVA.
    - `currency` (`string`): `"EUR"`.
    - `in_stock` (`boolean`): Disponibilidad general de la prenda.
    - `total_stock` (`integer >= 0`): Suma de unidades disponibles entre sus variantes.
    - `featured` (`boolean`): Indica si forma parte de los destacados de portada.
    - `attributes` (`object`): `{ "color": array<string>, "sizes": array<string>, "material": string }` (tallas y colores disponibles).
    - `primary_image` (`string`): URL absoluta de la foto principal de portada.
    - `images` (`array<string>`): Lista ordenada de URLs absolutas de las imágenes del producto.
    - `product_url` (`string`): Enlace público directo a la ficha de compra en MODAHUB.

#### Gestión de errores

| Código HTTP | `error.code` | Cuándo se produce | Cómo se devuelve |
| :---: | :--- | :--- | :--- |
| **400** | `INVALID_PARAMETER` | `limit` fuera de `1..100`, `page < 1`, `min_price < 0`, `min_price > max_price`, o valores fuera de los `enum` de `gender` / `sort`. | JSON de error estándar indicando el parámetro y restricción incumplida en `error.details`. |
| **401** | `MISSING_API_KEY` / `INVALID_API_KEY` | Petición sin cabecera `Authorization` o con token inexistente. | JSON de error estándar + cabecera `WWW-Authenticate: Bearer`. |
| **403** | `REVOKED_API_KEY` | Clave deshabilitada en el Backoffice. | JSON de error estándar con código `403`. |
| **429** | `RATE_LIMIT_EXCEEDED` | Exceso de peticiones por minuto para la clave actual. | JSON de error estándar + cabecera `Retry-After`. |

> **Nota**: Cuando una búsqueda válida no arroja coincidencias, **no se devuelve `404`**, sino `200 OK` con `"total_items": 0` y `"data": []`.

#### Ejemplo de uso

**Petición:**
```bash
curl -X GET "https://api.modahub.es/api/v1/external/catalog/products?gender=HOMBRE&min_price=30&max_price=90&in_stock=true&sort=price_asc&page=1&limit=2" \
  -H "Authorization: Bearer mh_live_9a87f2e1c3b4a5d6e7f8a9b0c1d2e3f4" \
  -H "Accept: application/json"
```

**Respuesta (`HTTP/1.1 200 OK`):**
```json
{
  "api_version": "1.0",
  "store": "MODAHUB Online",
  "total_items": 14,
  "pagination": {
    "page": 1,
    "limit": 2,
    "total_pages": 7,
    "has_next": true,
    "has_prev": false
  },
  "data": [
    {
      "id": 1024,
      "reference": "HM-1024",
      "name": "Cazadora Vaquera Rígida",
      "short_description": "Denim 100% algodón 14oz con costuras reforzadas.",
      "brand": "Levi's",
      "gender": "HOMBRE",
      "category": {
        "id": 2,
        "name": "Chaquetas y Cazadoras",
        "slug": "chaquetas-y-cazadoras"
      },
      "price": 59.99,
      "currency": "EUR",
      "in_stock": true,
      "total_stock": 48,
      "featured": true,
      "attributes": {
        "color": ["Azul Índigo", "Negro Azabache"],
        "sizes": ["S", "M", "L"],
        "material": "Denim Rígido 14oz (100% Algodón)"
      },
      "primary_image": "https://cdn.modahub.es/products/HM-1024/main.jpg",
      "images": [
        "https://cdn.modahub.es/products/HM-1024/main.jpg",
        "https://cdn.modahub.es/products/HM-1024/detail-1.jpg"
      ],
      "product_url": "https://modahub.es/productos/HM-1024"
    }
  ]
}
```

---

### 6.4. Ficha detallada de un producto

#### Breve descripción
Recupera toda la información pública de una prenda específica a partir de su identificador numérico (`id`) o su código de referencia único (`reference`), incluyendo la descripción larga, ruta completa de categoría, galería ordenada de imágenes, desglose exacto de variantes (`SKU`, talla, color y stock individual) y las valoraciones visibles moderadas por el administrador.

#### Ruta
```text
/catalog/products/{identifier}
```
*(URL completa: `https://api.modahub.es/api/v1/external/catalog/products/{identifier}`)*

#### Métodos soportados y funcionalidad
- **`GET`**: Obtiene el detalle íntegro de la prenda activa indicada en `{identifier}`. Acepta indistintamente el `id` entero (ej. `1024`) o la `reference` alfanumérica (ej. `HM-1024`, insensible a mayúsculas/minúsculas). No soporta métodos de escritura.

#### Parámetros recibidos

| Nombre | Ubicación | Tipo | Obligatorio | Rango / Valores permitidos | Descripción |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `Authorization` | Header | `string` | **Sí** | `Bearer mh_(live\|test)_...` | Clave de API activa del sistema externo. |
| `identifier` | Path | `string` | **Sí** | ID entero (`1..9999999`) o referencia `^[A-Za-z0-9-]{3,30}$` | Identificador numérico (`1024`) o código de referencia única de la prenda (`HM-1024`). |
| `include_reviews` | Query | `boolean` | No | `true` \| `false` (por defecto: `true`) | Si es `true`, incluye los comentarios de clientes marcados como visibles por moderación y la media de puntuación. |

#### Estructura de la petición y de la respuesta

- **Petición**: Sin cuerpo (*body*). Parámetro `{identifier}` en la ruta, parámetro opcional `include_reviews` en *query string* y cabecera `Authorization`.
- **Respuesta (`200 OK`)**:
  - `api_version` (`string`): `"1.0"`.
  - `store` (`string`): `"MODAHUB Online"`.
  - `data` (`object`):
    - `id` (`integer`), `reference` (`string`), `name` (`string`), `short_description` (`string`), `long_description` (`string`).
    - `brand` (`object`): `{ "id": integer, "name": string, "slug": string }`.
    - `gender` (`string`): `HOMBRE` | `MUJER` | `NINOS` | `NINAS`.
    - `category` (`object`): `{ "id": integer, "name": string, "slug": string, "parent": { "id": integer, "name": string } | null }`.
    - `material` (`string`): Composición textil principal.
    - `price` (`number`), `currency` (`"EUR"`), `featured` (`boolean`), `in_stock` (`boolean`), `total_stock` (`integer`).
    - `variants` (`array<object>`): Lista de combinaciones talla × color con `sku` (`string`), `size` (`string`), `color` (`string`), `color_hex` (`string`), `stock` (`integer >= 0`) e `in_stock` (`boolean`).
    - `images` (`array<object>`): Galería ordenada con `url` (`string`), `alt` (`string`), `is_primary` (`boolean`) y `order` (`integer`).
    - `reviews_summary` (`object | null`): `{ "average_rating": number (1.0..5.0), "visible_count": integer, "reviews": array<{ author, rating, comment, created_at }> }`.
    - `product_url` (`string`), `created_at` (`string`, ISO 8601), `updated_at` (`string`, ISO 8601).

#### Gestión de errores

| Código HTTP | `error.code` | Cuándo se produce | Cómo se devuelve |
| :---: | :--- | :--- | :--- |
| **400** | `INVALID_PARAMETER` | `{identifier}` contiene caracteres no permitidos o supera los 30 caracteres, o `include_reviews` no es booleano. | JSON de error estándar detallando el parámetro erróneo. |
| **401** | `MISSING_API_KEY` / `INVALID_API_KEY` | Ausencia o invalidez de la cabecera `Authorization`. | JSON de error estándar + cabecera `WWW-Authenticate: Bearer`. |
| **404** | `RESOURCE_NOT_FOUND` | No existe ninguna prenda con ese `id`/`reference`, o la prenda está desactivada (oculta) en el Backoffice. | JSON de error estándar con código `404`. |
| **429** | `RATE_LIMIT_EXCEEDED` | Cuota por minuto superada. | JSON de error estándar + cabecera `Retry-After`. |

#### Ejemplo de uso

**Petición:**
```bash
curl -X GET "https://api.modahub.es/api/v1/external/catalog/products/HM-1024?include_reviews=true" \
  -H "Authorization: Bearer mh_live_9a87f2e1c3b4a5d6e7f8a9b0c1d2e3f4" \
  -H "Accept: application/json"
```

**Respuesta (`HTTP/1.1 200 OK`):**
```json
{
  "api_version": "1.0",
  "store": "MODAHUB Online",
  "data": {
    "id": 1024,
    "reference": "HM-1024",
    "name": "Cazadora Vaquera Rígida",
    "short_description": "Denim 100% algodón 14oz con costuras reforzadas.",
    "long_description": "Cazadora de corte clásico confeccionada en denim rígido de 14 oz. Cierre de botones metálicos, dos bolsillos de pecho con solapa y bolsillos laterales. Lavar del revés a 30 ºC.",
    "brand": { "id": 1, "name": "Levi's", "slug": "levis" },
    "gender": "HOMBRE",
    "category": {
      "id": 2,
      "name": "Chaquetas y Cazadoras",
      "slug": "chaquetas-y-cazadoras",
      "parent": { "id": 1, "name": "Ropa de abrigo" }
    },
    "material": "Denim Rígido 14oz (100% Algodón)",
    "price": 59.99,
    "currency": "EUR",
    "featured": true,
    "in_stock": true,
    "total_stock": 48,
    "variants": [
      { "sku": "HM-1024-S-IND", "size": "S", "color": "Azul Índigo", "color_hex": "#1E3A5F", "stock": 14, "in_stock": true },
      { "sku": "HM-1024-M-IND", "size": "M", "color": "Azul Índigo", "color_hex": "#1E3A5F", "stock": 22, "in_stock": true },
      { "sku": "HM-1024-L-IND", "size": "L", "color": "Azul Índigo", "color_hex": "#1E3A5F", "stock": 3, "in_stock": true },
      { "sku": "HM-1024-XL-IND", "size": "XL", "color": "Azul Índigo", "color_hex": "#1E3A5F", "stock": 0, "in_stock": false },
      { "sku": "HM-1024-M-NEG", "size": "M", "color": "Negro Azabache", "color_hex": "#18181B", "stock": 9, "in_stock": true }
    ],
    "images": [
      {
        "url": "https://cdn.modahub.es/products/HM-1024/main.jpg",
        "alt": "Cazadora Vaquera Rígida vista frontal",
        "is_primary": true,
        "order": 1
      },
      {
        "url": "https://cdn.modahub.es/products/HM-1024/detail-1.jpg",
        "alt": "Detalle de costura y tejido denim 14oz",
        "is_primary": false,
        "order": 2
      }
    ],
    "reviews_summary": {
      "average_rating": 4.5,
      "visible_count": 2,
      "reviews": [
        {
          "author": "Usuario B.",
          "rating": 5,
          "comment": "El tejido denim es muy grueso y auténtico. Talla M perfecta.",
          "created_at": "2026-10-18T11:20:00Z"
        },
        {
          "author": "Usuario C.",
          "rating": 4,
          "comment": "Envío rápido por paquetería en 24h. Buena relación calidad-precio.",
          "created_at": "2026-10-25T16:05:00Z"
        }
      ]
    },
    "product_url": "https://modahub.es/productos/HM-1024",
    "created_at": "2026-09-03T09:00:00Z",
    "updated_at": "2026-11-07T10:30:00Z"
  }
}
```

---

### 6.5. Consulta de tablas auxiliares y atributos maestros

#### Breve descripción
Devuelve los diccionarios de atributos maestros mantenidos desde el Backoffice de MODAHUB (**marcas**, **tallas**, **colores** con muestra hexadecimal y **materiales**), junto con el número de prendas activas asociadas a cada valor, facilitando que los sitios web consumidores construyan selectores de filtrado sincronizados con el catálogo real.

#### Ruta
```text
/catalog/attributes
```
*(URL completa: `https://api.modahub.es/api/v1/external/catalog/attributes`)*

#### Métodos soportados y funcionalidad
- **`GET`**: Recupera todos los grupos de atributos maestros o únicamente el subconjunto indicado en el parámetro `type`. No soporta métodos de escritura.

#### Parámetros recibidos

| Nombre | Ubicación | Tipo | Obligatorio | Rango / Valores permitidos | Descripción |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `Authorization` | Header | `string` | **Sí** | `Bearer mh_(live\|test)_...` | Clave de API activa del sistema externo. |
| `type` | Query | `string` | No | Enum: `all`, `brands`, `sizes`, `colors`, `materials` (por defecto: `all`) | Permite solicitar únicamente una tabla auxiliar concreta para reducir el tamaño de la respuesta. |
| `only_in_use` | Query | `boolean` | No | `true` \| `false` (por defecto: `true`) | Si es `true`, excluye valores maestros que actualmente no estén asignados a ninguna prenda activa. |

#### Estructura de la petición y de la respuesta

- **Petición**: Sin cuerpo (*body*). Parámetros opcionales `type` y `only_in_use` en *query string* y cabecera `Authorization`.
- **Respuesta (`200 OK`)**:
  - `api_version` (`string`): `"1.0"`.
  - `store` (`string`): `"MODAHUB Online"`.
  - `attributes` (`object`): Contiene las claves solicitadas:
    - `brands` (`array<{ id, name, slug, product_count }>`).
    - `sizes` (`array<{ id, code, label, product_count }>`).
    - `colors` (`array<{ id, name, hex, product_count }>`).
    - `materials` (`array<{ id, name, product_count }>`).

#### Gestión de errores

| Código HTTP | `error.code` | Cuándo se produce | Cómo se devuelve |
| :---: | :--- | :--- | :--- |
| **400** | `INVALID_PARAMETER` | El parámetro `type` no coincide con ninguno de los valores permitidos (`all`, `brands`, `sizes`, `colors`, `materials`). | JSON de error estándar indicando los valores aceptados. |
| **401** | `MISSING_API_KEY` / `INVALID_API_KEY` | Falta la cabecera `Authorization` o la clave no es válida. | JSON de error estándar + cabecera `WWW-Authenticate: Bearer`. |
| **403** | `REVOKED_API_KEY` | Clave revocada o bloqueada. | JSON de error estándar con código `403`. |
| **429** | `RATE_LIMIT_EXCEEDED` | Límite de peticiones por minuto excedido. | JSON de error estándar + cabecera `Retry-After`. |

#### Ejemplo de uso

**Petición:**
```bash
curl -X GET "https://api.modahub.es/api/v1/external/catalog/attributes?type=all&only_in_use=true" \
  -H "Authorization: Bearer mh_live_9a87f2e1c3b4a5d6e7f8a9b0c1d2e3f4" \
  -H "Accept: application/json"
```

**Respuesta (`HTTP/1.1 200 OK`):**
```json
{
  "api_version": "1.0",
  "store": "MODAHUB Online",
  "attributes": {
    "brands": [
      { "id": 1, "name": "Levi's", "slug": "levis", "product_count": 31 },
      { "id": 2, "name": "Zara", "slug": "zara", "product_count": 48 },
      { "id": 3, "name": "Nike", "slug": "nike", "product_count": 27 },
      { "id": 4, "name": "Mango", "slug": "mango", "product_count": 22 }
    ],
    "sizes": [
      { "id": 1, "code": "XS", "label": "XS (Extra Small)", "product_count": 14 },
      { "id": 2, "code": "S", "label": "S (Small)", "product_count": 89 },
      { "id": 3, "code": "M", "label": "M (Medium)", "product_count": 112 },
      { "id": 4, "code": "L", "label": "L (Large)", "product_count": 95 },
      { "id": 5, "code": "XL", "label": "XL (Extra Large)", "product_count": 45 }
    ],
    "colors": [
      { "id": 1, "name": "Negro Azabache", "hex": "#18181B", "product_count": 52 },
      { "id": 2, "name": "Azul Índigo", "hex": "#1E3A5F", "product_count": 38 },
      { "id": 3, "name": "Blanco Crudo", "hex": "#F8FAFC", "product_count": 29 },
      { "id": 4, "name": "Rojo Carmín", "hex": "#B91C1C", "product_count": 18 }
    ],
    "materials": [
      { "id": 1, "name": "Algodón Orgánico 100%", "product_count": 64 },
      { "id": 2, "name": "Denim Rígido 14oz", "product_count": 22 },
      { "id": 3, "name": "Lana Virgen Térmica", "product_count": 15 },
      { "id": 4, "name": "Lino Natural", "product_count": 12 }
    ]
  }
}
```

---

## 7. Ejemplo rápido de integración desde otro proyecto (Python / JavaScript)

A continuación se incluye un fragmento mínimo de ejemplo en **JavaScript (`fetch` en servidor / Node.js)** para que otro equipo (p. ej., la web de un gimnasio o un hotel) obtenga las prendas destacadas en stock de una marca o categoría concreta:

```javascript
const MODAHUB_BASE_URL = "https://api.modahub.es/api/v1/external";
const MODAHUB_API_KEY = process.env.MODAHUB_API_KEY; // mh_live_...

async function obtenerEscaparateDeportivo() {
  const url = new URL(`${MODAHUB_BASE_URL}/catalog/products`);
  url.searchParams.set("brand", "Nike");
  url.searchParams.set("in_stock", "true");
  url.searchParams.set("limit", "4");

  const res = await fetch(url, {
    method: "GET",
    headers: {
      "Authorization": `Bearer ${MODAHUB_API_KEY}`,
      "Accept": "application/json"
    }
  });

  if (!res.ok) {
    const err = await res.json();
    throw new Error(`[MODAHUB ${res.status}] ${err.error.code}: ${err.error.message}`);
  }

  const payload = await res.json();
  return payload.data; // Array de productos listos para renderizar con imagen, precio y product_url
}
```
