#!/usr/bin/env bash
#
# Prepara el entorno local de desarrollo de MODAHUB.
#
#   - Levanta PostgreSQL con Docker Compose (si Docker está disponible).
#   - Crea el entorno virtual del backend e instala sus dependencias.
#   - Genera los archivos .env a partir de los .env.example si no existen.
#   - Instala las dependencias del frontend.
#
# Uso: bash practicas/scripts/setup.sh [--skip-database] [--skip-backend] [--skip-frontend]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PRACTICAS_DIR="$(dirname "$SCRIPT_DIR")"
BACKEND_DIR="$PRACTICAS_DIR/backend"
FRONTEND_DIR="$PRACTICAS_DIR/frontend"
COMPOSE_FILE="$PRACTICAS_DIR/docker-compose.yml"

SKIP_DATABASE=false
SKIP_BACKEND=false
SKIP_FRONTEND=false

for arg in "$@"; do
  case "$arg" in
    --skip-database) SKIP_DATABASE=true ;;
    --skip-backend) SKIP_BACKEND=true ;;
    --skip-frontend) SKIP_FRONTEND=true ;;
    *)
      echo "Opción desconocida: $arg" >&2
      exit 1
      ;;
  esac
done

step() {
  printf '\n==> %s\n' "$1"
}

require() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "No se encuentra '$1'. $2" >&2
    exit 1
  fi
}

if [ "$SKIP_DATABASE" = false ]; then
  step 'Base de datos PostgreSQL'
  if command -v docker >/dev/null 2>&1; then
    docker compose -f "$COMPOSE_FILE" up -d
    echo 'PostgreSQL levantado en localhost:5432 (usuario/contraseña/base: modahub).'
  else
    echo 'Aviso: Docker no está instalado o no está en el PATH.' >&2
    echo 'Levanta PostgreSQL manualmente en localhost:5432 con usuario, contraseña y base "modahub",' >&2
    echo 'o ajusta practicas/backend/.env. Consulta el README para la alternativa con PostgreSQL local.' >&2
  fi
fi

if [ "$SKIP_BACKEND" = false ]; then
  step 'Backend FastAPI'
  if command -v python3 >/dev/null 2>&1; then
    PYTHON=python3
  elif command -v python >/dev/null 2>&1; then
    PYTHON=python
  else
    echo "No se encuentra Python. Instala Python 3.11 o superior." >&2
    exit 1
  fi

  cd "$BACKEND_DIR"
  if [ ! -d .venv ]; then
    "$PYTHON" -m venv .venv
  fi
  # shellcheck disable=SC1091
  source .venv/bin/activate
  python -m pip install --upgrade pip
  pip install -r requirements.txt

  if [ ! -f .env ]; then
    cp .env.example .env
    echo 'Creado practicas/backend/.env a partir de .env.example.'
  fi
  deactivate
fi

if [ "$SKIP_FRONTEND" = false ]; then
  step 'Frontend Vue + Vite'
  require npm 'Instala Node.js 20.19 o superior.'

  cd "$FRONTEND_DIR"
  npm install
  if [ ! -f .env ]; then
    cp .env.example .env
    echo 'Creado practicas/frontend/.env a partir de .env.example.'
  fi
fi

step 'Entorno preparado'
cat <<'EOF'
Arranca el backend y el frontend en dos terminales:

  cd practicas/backend
  source .venv/bin/activate
  uvicorn app.main:app --reload --port 8000

  cd practicas/frontend
  npm run dev

Swagger:  http://localhost:8000/docs
Frontend: http://localhost:5173
EOF
