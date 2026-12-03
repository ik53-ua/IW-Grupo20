# DESIGN.md — MODAHUB (Sistema de Diseño)

> Extraído directamente de los mockups oficiales de Figma de **MODAHUB — Grupo 20** (27 pantallas: Sección A Cliente 1–15 y Sección B Backoffice 16–27).
> Este documento es la fuente de verdad visual para todo el frontend en Vue 3 (`practicas/frontend/`).

---

## 1. Tema Visual y Atmósfera

- **Identidad:** Editorial moderna de comercio electrónico de moda combinada con un backoffice limpio, contrastado y de alta legibilidad.
- **Dos superficies diferenciadas:**
  - **Zona Pública / Área Cliente:** Fondo claro luminoso (`#ffffff` y `#f8fafc`), bordes finos (`#e2e8f0`), acento índigo vibrante (`#4f46e5`) y botones de acción principales en negro pizarra (`#0f172a`) o índigo (`#4f46e5`).
  - **Panel de Administración (Backoffice):** Barra lateral fija oscura (`#0f172a`) con elementos activos en índigo (`#4f46e5`), contrastada con un área de trabajo clara (`#f8fafc`) y tarjetas blancas (`#ffffff`) con métricas KPI y tablas limpias.
- **Identidad de marca (Wordmark):**
  - Tienda pública: **`MODA`** (`#0f172a`) + **`HUB`** (`#4f46e5`), `Plus Jakarta Sans` ExtraBold (`800`), `24px`, `letter-spacing: -0.6px`.
  - Backoffice: icono prenda (`#818cf8`) + **`MODA`** (`#ffffff`) + **`ADMIN`** (`#818cf8`), `Plus Jakarta Sans` ExtraBold (`800`), `20px`.

---

## 2. Paleta de Colores y Roles Semánticos

### Marca y Acento (Indigo)
| Token CSS | Hex | Rol funcional |
| :--- | :--- | :--- |
| `--color-primary` | `#4f46e5` | Acento principal, texto `HUB`, subrayado de navegación activa, badge de carrito, enlace activo en sidebar admin, botones destacados |
| `--color-primary-hover` | `#4338ca` | Hover de botones primarios, texto de badges índigo |
| `--color-primary-light` | `#818cf8` | Acento `ADMIN` sobre fondo oscuro, enlaces secundarios en sidebar oscura |
| `--color-primary-soft` | `#e0e7ff` | Fondo de pills/badges informativos (`CATÁLOGO 100% ONLINE`), chips seleccionados |
| `--color-primary-tint` | `#eef2ff` | Fondo suave de secciones destacadas y degradado superior del Hero (`rgba(238,242,255,0.5)` → `#ffffff`) |

### Neutros (Escala Slate)
| Token CSS | Hex | Rol funcional |
| :--- | :--- | :--- |
| `--color-ink-900` | `#0f172a` | Títulos principales, botón `Iniciar Sesión`, fondo de sidebar del Backoffice |
| `--color-ink-800` | `#1e293b` | Hover de botones oscuros, separadores internos dentro de la sidebar admin |
| `--color-ink-700` | `#334155` | Texto principal destacado, títulos de sección y celdas de tabla |
| `--color-ink-600` | `#475569` | Enlaces de navegación inactivos, etiquetas secundarias e iconos |
| `--color-ink-500` | `#64748b` | Metadatos, migas de pan, subtítulos y texto de ayuda |
| `--color-ink-400` | `#94a3b8` | Placeholders de formularios y textos terciarios |
| `--color-ink-300` | `#cbd5e1` | Enlaces inactivos sobre la sidebar oscura del Backoffice |
| `--color-border` | `#e2e8f0` | Bordes de `1px` en header, tarjetas, inputs y tablas |
| `--color-surface-muted` | `#f1f5f9` | Divisores suaves y fondos secundarios de controles |
| `--color-surface-canvas` | `#f8fafc` | Fondo general de página, cabeceras de tabla y lienzo del Backoffice |
| `--color-surface-card` | `#ffffff` | Tarjetas, cabecera pública, inputs y modales |

### Estados Semánticos
| Estado | Texto / Icono | Fondo suave | Uso |
| :--- | :--- | :--- | :--- |
| **Éxito** (`success`) | `#059669` / `#16a34a` | `#ecfdf5` | En stock, pedido entregado, cuenta activa, pago confirmado |
| **Aviso** (`warning`) | `#b45309` / `#f59e0b` | `#fef3c7` | Pedido pendiente, stock bajo, estrellas de valoración |
| **Error** (`danger`) | `#dc2626` | `#fee2e2` | Sin stock, pago rechazado, usuario bloqueado, error de validación |
| **Info** (`info`) | `#2563eb` | `#dbeafe` | Pedido enviado / en tránsito, avisos de interoperabilidad |

---

## 3. Tipografía

- **Familia principal:** `'Plus Jakarta Sans', system-ui, -apple-system, sans-serif` (Google Fonts, pesos `400`, `500`, `600`, `700`, `800`).
- **Iconografía:** Iconos vectoriales limpios (`lucide-vue-next` con `stroke-width: 1.75` para equivalencia visual nítida con los iconos Font Awesome 6 de los mockups).

### Escala Tipográfica
| Nivel | Tamaño | Peso | Interlineado | Uso |
| :--- | :---: | :---: | :---: | :--- |
| **Hero / Display** | `36px` | `800` (ExtraBold) | `45px` | Titular principal de portada |
| **KPI Metric** | `28px` | `800` (ExtraBold) | `34px` | Cifras del Dashboard admin |
| **Logo Público** | `24px` | `800` (ExtraBold) | `32px` | Wordmark `MODAHUB` (`tracking: -0.6px`) |
| **Logo Admin / H2** | `20px` | `700–800` | `28px` | Wordmark `MODA ADMIN` y títulos de página |
| **H3 / Sección** | `18px` | `700` (Bold) | `28px` | Títulos de bloque y subsecciones |
| **Body Large** | `16px` | `400–600` | `24px` | Precios, descripciones de ficha de producto |
| **Body / Nav** | `14px` | `400–600` | `20px` | Navegación pública, formularios, texto estándar |
| **Admin Nav / Table** | `13px` | `600` (SemiBold) | `18px` | Enlaces de sidebar admin y filas de tablas |
| **UI Small / Button** | `12px` | `500–700` | `16px` | Botón `Iniciar Sesión`, badges, cabeceras de tabla |
| **Micro / Badge** | `10px–11px` | `600–700` | `14px` | Contador de carrito (`10px`), etiquetas auxiliares |

---

## 4. Componentes y Patrones UI

### Cabecera Pública (`PublicHeader`)
- **Altura:** `65px` en escritorio, fondo `#ffffff`, borde inferior `1px solid #e2e8f0`, posición `sticky top-0 z-30`.
- **Estructura izquierda:** Wordmark `MODAHUB` + navegación por géneros (`Hombre`, `Mujer`, `Niños`, `Niñas`) con estado activo en `#4f46e5` y borde inferior de `2px solid #4f46e5`.
- **Estructura central / desplegable:** Acceso rápido al buscador del catálogo.
- **Estructura derecha:**
  - Botón `Deseos` (icono corazón + contador).
  - Botón `Carrito` (icono carrito + badge circular `#4f46e5` de `16px` con número blanco `10px` Bold).
  - Botón `Iniciar Sesión` (`bg: #0f172a`, texto `#ffffff`, altura `32px`, `rounded-[8px]`, `12px` SemiBold) o menú de usuario autenticado (`Mi Perfil`, `Mis Pedidos`, acceso a Backoffice si es `ADMIN`, `Cerrar sesión`).

### Sidebar Backoffice (`AdminSidebar`)
- **Ancho fijo en desktop:** `256px` (`#0f172a`, `padding: 24px`, `gap: 28px`); en móvil se convierte en drawer desplegable.
- **Navegación (8 secciones del mockup):**
  1. `Dashboard` (`/admin`)
  2. `Catálogo Prendas` (`/admin/productos`)
  3. `Destacados Portada` (`/admin/destacados`)
  4. `Tablas Accesorias` (`/admin/tablas`)
  5. `Gestión Pedidos` (`/admin/pedidos`)
  6. `Usuarios` (`/admin/usuarios`)
  7. `Moderación` (`/admin/moderacion`)
  8. `API Interoperación` (`/admin/api`)
- **Item activo:** fondo `#4f46e5`, texto `#ffffff`, `border-radius: 8px`, `padding: 10px 12px`.
- **Item inactivo:** texto `#cbd5e1`, hover `rgba(255,255,255,0.08)` con texto `#ffffff`.
- **Pie de sidebar:** separado por `1px solid #1e293b` (`padding-top: 16px`), muestra nombre + email del admin y acción `Cerrar sesión` en `#818cf8`.

### Botones
- **Primario (Marca):** fondo `#4f46e5`, hover `#4338ca`, texto `#ffffff`, `radius: 8px`.
- **Primario Oscuro (Auth / Acción clave):** fondo `#0f172a`, hover `#1e293b`, texto `#ffffff`, `radius: 8px`.
- **Secundario / Outline:** fondo `#ffffff`, borde `1px solid #e2e8f0`, texto `#334155`, hover `#f8fafc`, `radius: 8px`.
- **Peligro:** fondo `#dc2626` (o suave `#fee2e2` con texto `#dc2626`), `radius: 8px`.

### Tarjetas, Inputs y Tablas
- **Tarjetas:** fondo `#ffffff`, borde `1px solid #e2e8f0`, `border-radius: 12px`, sombra `--shadow-sm`.
- **Inputs / Selects:** fondo `#ffffff`, borde `1px solid #e2e8f0`, `border-radius: 8px`, foco con borde `#4f46e5` y anillo `0 0 0 3px rgba(79,70,229,0.15)`.
- **Tablas (Backoffice y Detalle de pedido):** contenedor redondeado (`8px–12px`) con borde `#e2e8f0`, cabecera `#f8fafc` en texto `12px` SemiBold `#475569` y filas con divisores `#e2e8f0`.

---

## 5. Espaciado, Radios y Elevación

- **Ancho máximo del contenedor público:** `1280px` centrado con padding lateral adaptable (`16px` móvil, `24px` tablet, `32px` escritorio).
- **Escala de espaciado base:** múltiplos de `4px` (`4, 8, 12, 16, 20, 24, 28, 32, 48`).
- **Radios de borde:**
  - `--radius-xs`: `4px` (etiquetas de zona)
  - `--radius-sm`: `6px` (chips pequeños)
  - `--radius-md`: `8px` (botones, inputs, enlaces de sidebar)
  - `--radius-lg`: `12px` (tarjetas de producto, paneles admin)
  - `--radius-xl`: `16px` (hero, modales)
  - `--radius-full`: `9999px` (pills, avatares, badges de carrito)
- **Elevación (Sombras):**
  - `--shadow-sm`: `0 1px 3px 0 rgba(0,0,0,0.1), 0 1px 2px -1px rgba(0,0,0,0.1)`
  - `--shadow-md`: `0 4px 6px -1px rgba(0,0,0,0.1), 0 2px 4px -2px rgba(0,0,0,0.1)`
  - `--shadow-lg`: `0 10px 25px -5px rgba(0,0,0,0.1)`

---

## 6. Comportamiento Responsive

- **Breakpoints:**
  - Móvil: `< 768px` (menú hamburguesa en cabecera pública; sidebar del Backoffice como cajón deslizable con overlay).
  - Tablet: `768px – 1023px` (grid de catálogo a 2–3 columnas, buscador compacto).
  - Desktop: `≥ 1024px` (cabecera completa en una fila, catálogo en 3–4 columnas, sidebar del Backoffice fija de `256px`).
- **Accesibilidad:** objetivos táctiles mínimos de `40px` en móvil, estados `:focus-visible` claros en `#4f46e5`, contraste mínimo WCAG AA en textos y badges.

---

## 7. Reglas de Oro (Do's & Don'ts)

- **Sí:** usar siempre variables CSS de `src/styles/tokens.css` derivadas de este `DESIGN.md`; mantener coherencia entre las vistas públicas y el Backoffice; mostrar estados claros de carga (`loading`), vacío (`empty`) y error (`error`).
- **No:** introducir degradados llamativos o tipografías ajenas a `Plus Jakarta Sans`; mezclar navegación del Backoffice dentro del layout público; hardcodear colores fuera de la paleta definida.
