# MODAHUB · IW-Grupo20

Proyecto de la asignatura **Ingeniería Web** (Universidad de Alicante) para la tienda en
línea de prendas **MODAHUB**.

Este repositorio incluye el entorno local reproducible de desarrollo («hola mundo»):
un backend **FastAPI** conectado a **PostgreSQL** y un frontend **Vue + Vite** que
consume el endpoint de salud del backend.

## Stack

| Capa      | Tecnología                          |
| :-------- | :---------------------------------- |
| Backend   | FastAPI + Uvicorn (Python)           |
| Base de datos | PostgreSQL 16 (Docker Compose)   |
| Frontend  | Vue 3 + Vite                        |

## Estructura del proyecto

```text
IW-Grupo20/
├── practicas/
│   ├── backend/                  # API FastAPI
│   │   ├── app/
│   │   │   ├── api/routes/       # Routers HTTP (health)
│   │   │   ├── core/config.py    # Configuración desde .env
│   │   │   ├── db/session.py     # Motor y sesiones SQLAlchemy async
│   │   │   ├── schemas/         # Modelos Pydantic
│   │   │   └── main.py          # Punto de entrada + CORS + Swagger
│   │   ├── .env.example
│   │   └── requirements.txt
│   ├── frontend/                 # Aplicación Vue + Vite
│   │   ├── src/
│   │   │   ├── services/api.js  # Cliente del endpoint de salud
│   │   │   ├── App.vue
│   │   │   └── style.css
│   │   └── .env.example
│   ├── docs/                     # Documentación de la API y modelo de datos
│   ├── scripts/                  # Automatización del entorno (setup.ps1 / setup.sh)
│   └── docker-compose.yml        # PostgreSQL para desarrollo
└── teoria/
```

## Requisitos previos

- **Python 3.11+** y `pip`.
- **Node.js 20.19+** (o 22.12+) y `npm`.
- **Docker** con Docker Compose, o una instancia local de **PostgreSQL 16**.
- Git.

> En Windows, si `python` abre la Microsoft Store, instala Python desde
> [python.org](https://www.python.org/downloads/) y marca «Add python.exe to PATH».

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
uvicorn app.main:app --reload --port 8000

# Terminal 2
cd practicas/frontend
npm run dev
```

- Swagger: <http://localhost:8000/docs>
- Frontend: <http://localhost:5173>

## Arranque manual (paso a paso)

Ejecuta cada bloque en una terminal distinta (base de datos, backend y frontend).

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

Comprueba que responde:

- Swagger UI: <http://localhost:8000/docs>
- Endpoint de salud: <http://localhost:8000/api/health>

```json
{
  "status": "ok",
  "service": "MODAHUB API",
  "version": "0.1.0",
  "environment": "development",
  "database": "ok",
  "timestamp": "2026-12-07T10:00:00Z"
}
```

Si PostgreSQL no responde, el endpoint devuelve **HTTP 503** con
`"status": "degraded"` y `"database": "error"` (la API sigue viva).

### 3. Frontend Vue

```powershell
cd practicas/frontend
npm install
Copy-Item .env.example .env
npm run dev
```

En macOS/Linux usa `cp .env.example .env`. Abre <http://localhost:5173>: la página
muestra el estado del backend y de la conexión con PostgreSQL, con un botón para
volver a comprobar y la respuesta JSON del endpoint.

## Endpoints disponibles

| Método | Ruta         | Descripción                                             |
| :----- | :----------- | :------------------------------------------------------ |
| GET    | `/`          | Redirige a la documentación interactiva.                 |
| GET    | `/docs`      | Swagger UI de FastAPI.                                  |
| GET    | `/redoc`     | Documentación alternativa (ReDoc).                      |
| GET    | `/openapi.json` | Esquema OpenAPI de la API.                            |
| GET    | `/api/health` | Estado de la API y de la conexión con PostgreSQL.       |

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

### Frontend (`practicas/frontend/.env`)

| Variable             | Valor por defecto         | Descripción                     |
| :------------------- | :------------------------ | :------------------------------ |
| `VITE_API_BASE_URL`  | `http://localhost:8000`   | URL base del backend FastAPI.   |

## Comandos útiles

```bash
# Base de datos
docker compose -f practicas/docker-compose.yml logs -f postgres
docker compose -f practicas/docker-compose.yml down
docker compose -f practicas/docker-compose.yml down -v   # borra también los datos

# Frontend
cd practicas/frontend
npm run build      # compilación de producción en dist/
npm run preview    # sirve la compilación

# Backend (con el entorno virtual activado)
cd practicas/backend
uvicorn app.main:app --reload --port 8000
```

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
  puerto 8000 y que `VITE_API_BASE_URL` apunta a esa URL.

## Documentación del proyecto

En `practicas/docs/` se encuentran la documentación de la API de interoperación, el
diagrama del modelo de datos y el documento técnico del proyecto MODAHUB.
