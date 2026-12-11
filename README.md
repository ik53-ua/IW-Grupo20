# MODAHUB — Ingeniería Web (Grupo 20)

Repositorio oficial del **Grupo 20** para la asignatura **Ingeniería Web (Universidad de Alicante, Curso 2026–27)**.
Contiene los ejercicios de teoría y la práctica de la segunda parte: **MODAHUB**, tienda en línea de ropa con zona pública, área privada de cliente, backoffice de administración e interoperabilidad (TPVV, paquetería y API REST acotada por categorías).

- **Tablero Scrum:** [MODAHUB — Scrum Grupo 20](https://github.com/users/ik53-ua/projects/1)
- **Sistema de diseño (extraído de Figma):** [`practicas/frontend/DESIGN.md`](practicas/frontend/DESIGN.md)

---

## Stack Tecnológico

| Capa | Tecnología |
| :--- | :--- |
| **Frontend** | Vue 3 + Vite + TypeScript + Vue Router + Pinia + Axios |
| **Backend** | Python + FastAPI + SQLAlchemy (async) + Uvicorn |
| **Base de datos** | PostgreSQL 16 |
| **Entorno local** | Docker Compose (PostgreSQL) |
| **Diseño** | Figma (27 pantallas) → tokens en `practicas/frontend/DESIGN.md` |

---

## Estructura del Repositorio

```text
IW-Grupo20/
├── README.md                  # Guía del proyecto y metodología de Git/commits
├── teoria/                    # Ejercicios de la parte de teoría
└── practicas/
    ├── backend/               # API REST (FastAPI + SQLAlchemy async)
    │   ├── app/
    │   │   ├── api/routes/     # Routers HTTP (salud, catálogo, autenticación)
    │   │   ├── core/config.py  # Configuración (.env) y seguridad (JWT/Argon2)
    │   │   ├── db/session.py   # Motor y sesiones de SQLAlchemy + asyncpg
    │   │   ├── db/base.py      # Base declarativa (convención de nombres)
    │   │   ├── models/         # Modelos SQLAlchemy (21 entidades)
    │   │   ├── schemas/       # Modelos Pydantic
    │   │   └── main.py        # FastAPI + CORS + Swagger
    │   ├── alembic/           # Migraciones de la base de datos
    │   ├── alembic.ini
    │   ├── .env.example
    │   └── requirements.txt
    ├── frontend/              # SPA en Vue 3 + Vite + TypeScript
    │   ├── DESIGN.md          # Sistema de diseño oficial extraído de Figma
    │   ├── src/               # Layouts, vistas, rutas, stores, servicios HTTP y tokens CSS
    │   └── .env.example
    ├── docs/                  # Documentación técnica (API, modelo de datos, etc.)
    ├── scripts/               # Automatización del entorno (setup.ps1 / setup.sh)
    └── docker-compose.yml     # PostgreSQL para desarrollo
```

---

## Requisitos previos

- **Python 3.11+** y `pip`.
- **Node.js 20.19+** (o 22.12+) y `npm`.
- **Docker** con Docker Compose, o una instancia local de **PostgreSQL 16**.
- Git.

> En Windows, si `python` abre la Microsoft Store, instala Python desde
> [python.org](https://www.python.org/downloads/) y marca «Add python.exe to PATH».

---

## Puesta en marcha automatizada

El script de configuración deja el entorno listo para cualquier persona que clone el
repositorio: levanta PostgreSQL con Docker Compose, crea el entorno virtual del backend,
instala las dependencias de backend y frontend y genera los `.env` a partir de los
`.env.example` (sin sobrescribir los que ya existan).

**Windows (PowerShell):**

```powershell
.\practicas\scripts\setup.ps1
```

**macOS / Linux:**

```bash
bash practicas/scripts/setup.sh
```

Opciones disponibles: `-SkipDatabase`, `-SkipBackend` y `-SkipFrontend` en PowerShell;
`--skip-database`, `--skip-backend` y `--skip-frontend` en Bash.

Después arranca backend y frontend en dos terminales:

```bash
# Terminal 1
cd practicas/backend
alembic upgrade head   # crea/actualiza las tablas (ver «Migraciones»)
uvicorn app.main:app --reload --port 8000

# Terminal 2
cd practicas/frontend
npm run dev
```

- Frontend: <http://localhost:5173>
- Swagger: <http://localhost:8000/docs>
- Salud del backend: <http://localhost:8000/api/health>

---

## Arranque manual (paso a paso)

### 1. Base de datos PostgreSQL

Desde la raíz del repositorio:

```bash
docker compose -f practicas/docker-compose.yml up -d
docker compose -f practicas/docker-compose.yml ps
```

El contenedor se llama `modahub-postgres`, expone el puerto `5432` y crea la base de
datos `modahub` con usuario y contraseña `modahub`. Los datos se conservan en el volumen
`modahub_pgdata`.

<details>
<summary>Alternativa: PostgreSQL instalado en local</summary>

Crea el usuario y la base de datos con las mismas credenciales:

```sql
CREATE USER modahub WITH PASSWORD 'modahub';
CREATE DATABASE modahub OWNER modahub;
```

Si tu PostgreSQL local usa otro puerto, ajústalo en `practicas/backend/.env`.
</details>

### 2. Backend FastAPI

```powershell
cd practicas/backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```

En macOS/Linux:

```bash
cd practicas/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Vue

```powershell
cd practicas/frontend
npm install
Copy-Item .env.example .env
npm run dev
```

En macOS/Linux usa `cp .env.example .env`. La aplicación queda en
<http://localhost:5173>.

El frontend usa `VITE_API_BASE_URL=/api` por defecto y el proxy de Vite redirige
`/api` a `http://localhost:8000` durante el desarrollo, por lo que no hace falta CORS
en local. La comprobación de salud está integrada en la Home («Estado del entorno»).

---

## Variables de entorno

Los archivos `.env` no se suben al repositorio (están en `.gitignore`); se copian desde
los `.env.example` correspondientes.

### Backend (`practicas/backend/.env`)

| Variable                | Valor por defecto                          | Descripción                              |
| :---------------------- | :----------------------------------------- | :--------------------------------------- |
| `APP_NAME`              | `MODAHUB API`                              | Nombre mostrado en Swagger.               |
| `APP_VERSION`           | `0.1.0`                                    | Versión de la API.                       |
| `ENVIRONMENT`           | `development`                              | Entorno de ejecución.                    |
| `DEBUG`                 | `false`                                    | Activa el eco SQL de SQLAlchemy.          |
| `POSTGRES_USER`         | `modahub`                                  | Usuario de PostgreSQL.                   |
| `POSTGRES_PASSWORD`     | `modahub`                                  | Contraseña de PostgreSQL.                 |
| `POSTGRES_HOST`         | `localhost`                                | Host de la base de datos.                |
| `POSTGRES_PORT`         | `5432`                                     | Puerto de la base de datos.              |
| `POSTGRES_DB`           | `modahub`                                  | Nombre de la base de datos.              |
| `BACKEND_CORS_ORIGINS`   | `["http://localhost:5173","http://127.0.0.1:5173"]` | Orígenes permitidos (JSON).     |
| `JWT_SECRET_KEY`        | `dev-secret-cambiar-en-produccion`         | Secreto para firmar los JWT.             |
| `JWT_ALGORITHM`         | `HS256`                                    | Algoritmo de firma.                     |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60`                                 | Caducidad del token de acceso (minutos). |

### Frontend (`practicas/frontend/.env`)

| Variable             | Valor por defecto | Descripción                                                        |
| :------------------- | :---------------- | :----------------------------------------------------------------- |
| `VITE_API_BASE_URL`  | `/api`            | URL base de la API; en desarrollo se resuelve con el proxy de Vite. |

---

## Migraciones de base de datos (Alembic)

Los modelos están en `practicas/backend/app/models/` y siguen el diagrama
`practicas/docs/modelo-datos.puml` (21 tablas y los ENUM `estado_pedido`, `estado_pago`
y `rol_usuario`). Alembic usa la misma conexión que la API (variables `POSTGRES_*` del
`.env`). Con el entorno virtual activado y desde `practicas/backend`:

```bash
alembic upgrade head        # aplica todas las migraciones pendientes
alembic current             # muestra la revisión aplicada
alembic downgrade -1        # deshace la última migración
alembic check               # comprueba que los modelos y la BD coinciden
```

Al cambiar un modelo, genera una nueva migración y **revísala** antes de subirla:

```bash
alembic revision --autogenerate -m "descripcion del cambio"
```

Si añades un tipo ENUM nuevo, créalo y bórralo explícitamente en la migración, como en
la migración inicial: autogenerate no lo borra en `downgrade`.

## Datos iniciales para desarrollo y pruebas

Con PostgreSQL levantado y el entorno virtual activado, ejecuta desde `practicas/backend`:

```bash
python -m pip install -r requirements.txt
python -m alembic upgrade head
python -m app.db.seed
python -m app.db.seed  # repetir para comprobar la idempotencia
```

La carga usa la configuración `POSTGRES_*` del backend y requiere que
`ENVIRONMENT` sea `development` (valor predeterminado), `test` o `testing`.
Inserta las filas que faltan en una única transacción y conserva las ediciones
locales de las filas existentes, incluidos el stock y las contraseñas.

En una base recién migrada quedan cuatro géneros (Hombre, Mujer, Niños y Niñas),
siete categorías (cuatro subcategorías), tres marcas, seis colores con hexadecimal,
nueve tallas y cuatro materiales. El catálogo incluye cuatro prendas, tres destacadas,
cinco fotos locales y dieciséis variantes, dos de ellas agotadas.

| Cuenta de prueba | Rol |
| :--- | :--- |
| `admin@modahub.test` | `ADMIN` |
| `lucia@modahub.test` | `CLIENTE` |
| `marcos@modahub.test` | `CLIENTE` |

La contraseña inicial de estas cuentas de prueba es `ModahubDemo2026!` y
se guarda como hash Argon2id. La clave local `mh_test_iw2026_g20_sandbox`
se guarda como hash SHA-256, tiene un límite de 30 peticiones por minuto y
queda vinculada a `chaquetas-y-cazadoras` y `camisas`.

Para comprobar la carga con PostgreSQL en Docker, abre una consola SQL desde la raíz:

```bash
docker compose -f practicas/docker-compose.yml exec postgres psql -U modahub -d modahub
```

```sql
SELECT p.referencia, p.destacado, count(v.id) AS variantes,
       count(*) FILTER (WHERE v.stock = 0) AS agotadas
FROM producto p
JOIN variante v ON v.producto_id = p.id
WHERE p.referencia LIKE 'DEMO-%'
GROUP BY p.referencia, p.destacado
ORDER BY p.referencia;

SELECT u.email AS administrador, c.slug AS categoria
FROM api_key k
JOIN usuario u ON u.id = k.admin_id
JOIN api_key_categoria a ON a.api_key_id = k.id
JOIN categoria c ON c.id = a.categoria_id
WHERE k.clave_hash = encode(sha256(convert_to('mh_test_iw2026_g20_sandbox', 'UTF8')), 'hex')
ORDER BY c.slug;
```

Con Vite en marcha puedes ver las prendas de prueba en
<http://localhost:5173/catalogo> y las imágenes del seed en
<http://localhost:5173/seed/catalogo/cazadora-cabo.jpg>. Los endpoints de catálogo y
autenticación ya están disponibles; la interoperabilidad sigue pendiente de su issue.

---

## Endpoints disponibles

| Método | Ruta            | Descripción                                             |
| :----- | :-------------- | :------------------------------------------------------ |
| GET    | `/`             | Redirige a la documentación interactiva.                 |
| GET    | `/docs`         | Swagger UI de FastAPI.                                   |
| GET    | `/redoc`        | Documentación alternativa (ReDoc).                       |
| GET    | `/openapi.json` | Esquema OpenAPI de la API.                                |
| GET    | `/api/health`   | Estado de la API y de la conexión con PostgreSQL.         |
| POST   | `/api/auth/register` | Crea una cuenta de cliente (email único, contraseña ≥ 8). |
| POST   | `/api/auth/login` | Valida las credenciales y devuelve un JWT.            |
| POST   | `/api/auth/logout` | Revoca el JWT actual (requiere autenticación).        |
| GET    | `/api/auth/me`  | Datos del usuario autenticado (requiere autenticación).   |
| GET    | `/api/catalogo/destacados` | Prendas destacadas de la portada.           |
| GET    | `/api/catalogo/filtros` | Opciones de filtrado, categorías y precio máximo. |
| GET    | `/api/products` | Búsqueda, filtrado, ordenación y paginación del catálogo público. |

`/api/health` devuelve `200` con `status: ok` y `database: ok` si todo funciona, o
`503` con `status: degraded` y `database: error` si PostgreSQL no responde.

### Autenticación

Las rutas protegidas esperan la cabecera `Authorization: Bearer <token>`. El token se
obtiene en `/api/auth/login`, se firma con `JWT_SECRET_KEY` (cámbialo fuera de
desarrollo) y caduca según `ACCESS_TOKEN_EXPIRE_MINUTES`.

- Las contraseñas se almacenan con **Argon2id** (nunca en claro) y deben cumplir la
  política: mínimo 8 caracteres, una mayúscula, un número y un carácter especial. Se
  rechazan secuencias fáciles (`1234`, `abcd`), repeticiones (`aaaa`) y palabras comunes
  (`password`, `admin`, `qwerty`). El formulario de registro muestra los requisitos en
  tiempo real.
- El registro público crea siempre cuentas con rol `CLIENTE`; los `ADMIN` salen de los
  seeds o del backoffice.
- Los usuarios con `activo = false` no pueden iniciar sesión ni usar un token ya emitido.
- El logout guarda el `jti` del token en la tabla `token_revocado`, de modo que deja de
  ser válido aunque aún no haya caducado.

Con los seeds cargados puedes entrar como `admin@modahub.test` o `lucia@modahub.test`
con la contraseña `ModahubDemo2026!`. En Swagger pulsa **Authorize** e introduce el
token devuelto por el login.

### Probar el catálogo público

Arranca FastAPI y Vite después de aplicar las migraciones y cargar los seeds.

- Abre [el catálogo agrupado por género y categoría](http://localhost:5173/catalogo/mujer?categoria=partes-de-arriba).
  Con los seeds, la categoría padre incluye la camisa de lino. Cambia la selección a
  `Camisas` y comprueba las migas de pan, los recuentos y los chips al combinar los filtros.
- Abre [el catálogo con dos prendas por página](http://localhost:5173/catalogo?limit=2&sort=price_asc).
  Con los seeds puedes pasar a la segunda página y volver con el historial del navegador.
- Abre [una búsqueda con una errata](http://localhost:5173/catalogo?q=cazadora+bakero).
  Aparece la sugerencia «cazadora vaquera» con un resultado y recomendaciones de la portada.
- En el buscador del catálogo, escribe `cam` para ver el autocompletado, o busca
  `#DEMO-CAM-001` para comprobar una referencia.

La API acepta `q`, `genero` (por ejemplo `MUJER`), `categoria` y `marca` por
slug, `talla` por código, `color` y `material` por nombre, `min_price` y
`max_price` en euros, `sort` (`newest`, `price_asc`, `price_desc`, `name_asc`),
`page` y `limit` (de 1 a 50, por defecto 12). Puedes repetir un parámetro de
categoría, marca, talla, color o material para incluir varias opciones del mismo grupo.
Los grupos se combinan entre sí. Talla y color deben coincidir en la misma variante.

Puedes probar los filtros en Swagger o directamente desde PowerShell:

```powershell
Invoke-RestMethod 'http://localhost:8000/api/products?genero=MUJER&categoria=partes-de-arriba&talla=S&color=Crudo&max_price=45'
```

---

## Verificación rápida

```bash
# Base de datos levantada y sana
docker compose -f practicas/docker-compose.yml ps

# Backend (con uvicorn en marcha)
curl http://localhost:8000/api/health

# Frontend: comprobación de tipos + build de producción
cd practicas/frontend
npm run build
```

También puedes abrir <http://localhost:8000/docs> y ejecutar el endpoint desde Swagger.

---

## Metodología de Git y Commits

Para trabajar en equipo sin conflictos y mantener trazabilidad total con el tablero Scrum de GitHub, todo el grupo sigue **GitFlow simplificado (`main` + `develop`) + Conventional Commits**.

### 1. Ramas principales y de trabajo

- **`main`**: rama estable de entregas (solo recibe merges desde `develop` al cerrar un sprint o entrega).
- **`develop`**: rama de integración donde se unen todas las tareas completadas del sprint.
- **Ramas por issue**: nunca se trabaja directamente sobre `main` ni `develop`. Al coger una issue del tablero:
  1. Cambia su estado en GitHub Projects de `Unclaimed` a `In Progress` y asígnatela.
  2. Crea una rama actualizada desde **`develop`** con el formato:
     ```text
     <tipo>/<numero-issue>-<descripcion-corta>
     ```
     **Ejemplos:**
     - `feat/9-frontend-layout`
     - `feat/10-auth-jwt`
     - `fix/14-perfil-direcciones`
     - `docs/4-api-interoperacion`

### 2. Formato de Commits (Conventional Commits)

Cada commit debe ser **atómico** (un cambio lógico y compilable) y seguir el formato:

```text
<tipo>(<ámbito>): <descripción breve en imperativo> (#<issue>)
```

#### Tipos permitidos

| Tipo | Cuándo usarlo |
| :--- | :--- |
| `feat` | Nueva funcionalidad visible para el usuario o endpoint nuevo |
| `fix` | Corrección de un fallo o comportamiento incorrecto |
| `style` | Ajustes puramente visuales/CSS o formato sin cambiar lógica |
| `refactor` | Reestructuración de código sin añadir funcionalidad ni corregir bugs |
| `docs` | Cambios en documentación (`README.md`, `DESIGN.md`, memoria, API) |
| `chore` | Configuración, dependencias, tooling, esqueleto inicial (`vite`, `eslint`, `.env.example`) |
| `test` | Creación o actualización de pruebas unitarias / integración |

#### Ámbitos (`scope`) recomendados

`repo`, `frontend`, `backend`, `bd`, `auth`, `catalogo`, `cliente`, `backoffice`, `checkout`, `api`

#### Ejemplos correctos

```bash
docs(repo): documentar proyecto y metodología de commits en README
docs(frontend): añadir DESIGN.md extraído de los mockups de Figma
chore(frontend): crear esqueleto inicial de Vue 3 + Vite + TypeScript (#9)
feat(frontend): implementar cabecera pública responsive y footer (#9)
feat(frontend): configurar rutas públicas, de cliente y backoffice en Vue Router (#9)
fix(auth): renovar cabecera Authorization al restaurar sesión (#10)
```

### 3. Pull Request y Cierre de Issue

1. Sube tu rama (`git push -u origin feat/9-frontend-layout`) y abre un **Pull Request** contra **`develop`** (nunca directamente contra `main`).
2. Referencia la issue en la descripción (`Refs #<numero-issue>` o `Closes #<numero-issue>`), verifica que compila (`npm run build` en frontend / tests en backend) y que no se suben archivos locales (`.env`, `.DS_Store`, `node_modules/`).
3. Al finalizar el sprint (cuando todo esté integrado y probado en `develop`), se abre un PR de **`develop` → `main`** para cerrar la entrega.

---

## Solución de problemas

- **`python` no se reconoce en Windows**: instala Python y añádelo al `PATH`, o usa el
  lanzador `py -3`.
- **PowerShell bloquea `Activate.ps1`**: ejecuta
  `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` en esa terminal y vuelve
  a activar el entorno virtual.
- **El puerto 5432 está ocupado**: crea `practicas/.env` con `POSTGRES_PORT=5435`
  (Docker Compose lo lee automáticamente) y ajusta `POSTGRES_PORT` en
  `practicas/backend/.env`.
- **`/api/health` devuelve `database: error`**: comprueba que el contenedor está
  levantado (`docker compose ... ps`), que las credenciales coinciden y que
  `POSTGRES_HOST=localhost`.
- **Error de CORS en el navegador**: añade el origen exacto del frontend a
  `BACKEND_CORS_ORIGINS` (formato JSON) y reinicia el backend.
- **El frontend indica «Backend no disponible»**: revisa que el backend escucha en el
  puerto 8000 y que el proxy de Vite (o `VITE_API_BASE_URL`) apunta a esa URL.

---

## Documentación del proyecto

En `practicas/docs/` se encuentran la documentación de la API de interoperación, el
diagrama del modelo de datos y el documento técnico del proyecto MODAHUB.
