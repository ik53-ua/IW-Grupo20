#requires -Version 5.1
<#
.SYNOPSIS
    Prepara el entorno local de desarrollo de MODAHUB.

.DESCRIPTION
    - Levanta PostgreSQL con Docker Compose (si Docker está disponible).
    - Crea el entorno virtual del backend e instala sus dependencias.
    - Genera los archivos .env a partir de los .env.example si no existen.
    - Instala las dependencias del frontend.

.EXAMPLE
    .\practicas\scripts\setup.ps1

.EXAMPLE
    .\practicas\scripts\setup.ps1 -SkipDatabase
#>
param(
    [switch]$SkipDatabase,
    [switch]$SkipBackend,
    [switch]$SkipFrontend
)

$ErrorActionPreference = 'Stop'

$PracticasDir = Split-Path -Parent $PSScriptRoot
$BackendDir = Join-Path $PracticasDir 'backend'
$FrontendDir = Join-Path $PracticasDir 'frontend'
$ComposeFile = Join-Path $PracticasDir 'docker-compose.yml'

function Write-Step {
    param([string]$Message)
    Write-Host "`n==> $Message" -ForegroundColor Cyan
}

function Assert-Command {
    param([string]$Name, [string]$Hint)
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "No se encuentra '$Name'. $Hint"
    }
}

if (-not $SkipDatabase) {
    Write-Step 'Base de datos PostgreSQL'

    if (Get-Command docker -ErrorAction SilentlyContinue) {
        & docker compose -f $ComposeFile up -d
        if ($LASTEXITCODE -ne 0) {
            throw 'No se pudo levantar PostgreSQL con Docker Compose. Comprueba que Docker Desktop/Engine esté en ejecución.'
        }
        Write-Host 'PostgreSQL levantado en localhost:5432 (usuario/contraseña/base: modahub).'
    }
    else {
        Write-Warning @'
Docker no está instalado o no está en el PATH.
Levanta PostgreSQL manualmente en localhost:5432 con usuario, contraseña y base de datos "modahub",
o ajusta practicas/backend/.env. Consulta el README para la alternativa con PostgreSQL local.
'@
    }
}

if (-not $SkipBackend) {
    Write-Step 'Backend FastAPI'
    Assert-Command python 'Instala Python 3.11 o superior y añádelo al PATH.'

    Push-Location $BackendDir
    try {
        if (-not (Test-Path '.venv')) {
            python -m venv .venv
        }

        $Python = Join-Path (Get-Location) '.venv\Scripts\python.exe'
        & $Python -m pip install --upgrade pip
        & $Python -m pip install -r requirements.txt
        if ($LASTEXITCODE -ne 0) {
            throw 'Falló la instalación de las dependencias del backend.'
        }

        if (-not (Test-Path '.env')) {
            Copy-Item '.env.example' '.env'
            Write-Host 'Creado practicas/backend/.env a partir de .env.example.'
        }
    }
    finally {
        Pop-Location
    }
}

if (-not $SkipFrontend) {
    Write-Step 'Frontend Vue + Vite'
    Assert-Command npm 'Instala Node.js 20.19 o superior.'

    Push-Location $FrontendDir
    try {
        npm install
        if ($LASTEXITCODE -ne 0) {
            throw 'Falló la instalación de las dependencias del frontend.'
        }

        if (-not (Test-Path '.env')) {
            Copy-Item '.env.example' '.env'
            Write-Host 'Creado practicas/frontend/.env a partir de .env.example.'
        }
    }
    finally {
        Pop-Location
    }
}

Write-Step 'Entorno preparado'
Write-Host @'
Arranca el backend y el frontend en dos terminales:

  cd practicas/backend
  .\.venv\Scripts\Activate.ps1
  uvicorn app.main:app --reload --port 8000

  cd practicas/frontend
  npm run dev

Swagger:  http://localhost:8000/docs
Frontend: http://localhost:5173
'@
