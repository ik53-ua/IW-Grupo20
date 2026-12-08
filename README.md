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
| **Backend** | Python + FastAPI + SQLAlchemy + Alembic |
| **Base de datos** | PostgreSQL |
| **Diseño** | Figma (27 pantallas) → tokens en `practicas/frontend/DESIGN.md` |

---

## Estructura del Repositorio

```text
IW-Grupo20/
├── README.md                  # Guía del proyecto y metodología de Git/commits
├── teoria/                    # Ejercicios de la parte de teoría
└── practicas/
    ├── backend/               # API REST (FastAPI + SQLAlchemy + Alembic)
    ├── frontend/              # SPA en Vue 3 + Vite + TypeScript
    │   ├── DESIGN.md          # Sistema de diseño oficial extraído de Figma
    │   └── src/               # Layouts, vistas, rutas, stores, servicios HTTP y tokens CSS
    └── docs/                  # Documentación técnica (API, modelo de datos, etc.)
```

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

## Arranque rápido del Frontend

```bash
cd practicas/frontend
cp .env.example .env
npm install
npm run dev
```

Compilación de comprobación (TypeScript + Vite):

```bash
npm run build
```
