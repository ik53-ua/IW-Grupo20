import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

declare module 'vue-router' {
  interface RouteMeta {
    title?: string
    description?: string
    issue?: string
    zone?: string
    requiresAuth?: boolean
    requiresAdmin?: boolean
    guestOnly?: boolean
  }
}

const PublicLayout = () => import('@/layouts/PublicLayout.vue')
const AdminLayout = () => import('@/layouts/AdminLayout.vue')
const PlaceholderView = () => import('@/views/PlaceholderView.vue')
const CatalogView = () => import('@/views/CatalogView.vue')

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    component: PublicLayout,
    children: [
      {
        path: '',
        name: 'home',
        component: () => import('@/views/HomeView.vue'),
        meta: { title: 'Portada', zone: 'Zona Pública', issue: 'Issue #11' },
      },
      {
        path: 'catalogo',
        name: 'catalog',
        component: CatalogView,
        meta: {
          title: 'Catálogo de Prendas',
          description: 'Navegación, búsqueda flexible, filtros por marca/talla/color/precio, ordenación y paginación.',
          zone: 'Zona Pública',
          issue: 'Issue #12',
        },
      },
      {
        path: 'catalogo/:genero',
        name: 'catalog-genre',
        component: CatalogView,
        meta: {
          title: 'Catálogo por Género',
          description: 'Listado filtrado por género y categoría con migas de pan y autocompletado.',
          zone: 'Zona Pública',
          issue: 'Issue #12',
        },
      },
      {
        path: 'producto/:id',
        name: 'product-detail',
        component: PlaceholderView,
        meta: {
          title: 'Ficha de Producto',
          description: 'Galería de fotos múltiples, selector de variantes (talla × color), stock y reseñas moderadas.',
          zone: 'Zona Pública',
          issue: 'Issue #13',
        },
      },
      {
        path: 'login',
        name: 'login',
        component: () => import('@/views/LoginView.vue'),
        meta: { title: 'Iniciar Sesión', zone: 'Autenticación', issue: 'Issue #10', guestOnly: true },
      },
      {
        path: 'registro',
        name: 'register',
        component: () => import('@/views/RegisterView.vue'),
        meta: {
          title: 'Registro de Nuevo Cliente',
          description: 'Alta de cuenta con validación de email único y requisitos de contraseña.',
          zone: 'Autenticación',
          issue: 'Issue #10',
          guestOnly: true,
        },
      },
      {
        path: 'deseos',
        name: 'wishlist',
        component: PlaceholderView,
        meta: {
          title: 'Lista de Deseos',
          description: 'Prendas guardadas por el cliente con opción de mover al carrito.',
          zone: 'Área Cliente',
          issue: 'Issue #15',
          requiresAuth: true,
        },
      },
      {
        path: 'carrito',
        name: 'cart',
        component: PlaceholderView,
        meta: {
          title: 'Carrito de la Compra',
          description: 'Carrito persistente en base de datos entre sesiones con ajuste de cantidades.',
          zone: 'Área Cliente',
          issue: 'Issue #16',
          requiresAuth: true,
        },
      },
      {
        path: 'checkout',
        name: 'checkout',
        component: PlaceholderView,
        meta: {
          title: 'Checkout y Envío',
          description: 'Verificación de stock, selección de dirección de entrega y conexión con TPVV.',
          zone: 'Área Cliente',
          issue: 'Issue #20',
          requiresAuth: true,
        },
      },
      {
        path: 'pedidos',
        name: 'orders',
        component: PlaceholderView,
        meta: {
          title: 'Mis Pedidos',
          description: 'Historial de pedidos realizados y seguimiento de estados en curso.',
          zone: 'Área Cliente',
          issue: 'Issue #23',
          requiresAuth: true,
        },
      },
      {
        path: 'pedidos/:id',
        name: 'order-detail',
        component: PlaceholderView,
        meta: {
          title: 'Detalle de Pedido',
          description: 'Líneas del pedido, número de seguimiento, historial de estados y cancelación si pendiente.',
          zone: 'Área Cliente',
          issue: 'Issue #23',
          requiresAuth: true,
        },
      },
      {
        path: 'perfil',
        name: 'profile',
        component: PlaceholderView,
        meta: {
          title: 'Mi Perfil',
          description: 'Datos personales, libreta de direcciones de envío y cambio de contraseña.',
          zone: 'Área Cliente',
          issue: 'Issue #14',
          requiresAuth: true,
        },
      },
      {
        path: ':pathMatch(.*)*',
        name: 'not-found',
        component: () => import('@/views/NotFoundView.vue'),
        meta: { title: 'Página no encontrada', zone: 'Zona Pública' },
      },
    ],
  },
  {
    path: '/admin/login',
    name: 'admin-login',
    component: () => import('@/views/admin/AdminLoginView.vue'),
    meta: { title: 'Acceso Backoffice', zone: 'Backoffice', issue: 'Issue #17' },
  },
  {
    path: '/admin',
    component: AdminLayout,
    meta: { requiresAuth: true, requiresAdmin: true, zone: 'Backoffice' },
    children: [
      {
        path: '',
        name: 'admin-dashboard',
        component: PlaceholderView,
        meta: {
          title: 'Dashboard',
          description: 'Métricas de ventas, pedidos por estado, prendas más vendidas y alertas de stock.',
          zone: 'Backoffice',
          issue: 'Issue #17',
        },
      },
      {
        path: 'productos',
        name: 'admin-products',
        component: PlaceholderView,
        meta: {
          title: 'Catálogo de Prendas',
          description: 'CRUD completo de prendas, galería de fotos, foto principal y variantes (talla × color).',
          zone: 'Backoffice',
          issue: 'Issue #19',
        },
      },
      {
        path: 'destacados',
        name: 'admin-featured',
        component: PlaceholderView,
        meta: {
          title: 'Destacados de Portada',
          description: 'Selección y ordenación de productos destacados mostrados en la Home.',
          zone: 'Backoffice',
          issue: 'Issue #19',
        },
      },
      {
        path: 'tablas',
        name: 'admin-aux-tables',
        component: PlaceholderView,
        meta: {
          title: 'Tablas Accesorias',
          description: 'Mantenimiento de géneros, categorías jerárquicas, marcas, colores, tallas y materiales.',
          zone: 'Backoffice',
          issue: 'Issue #18',
        },
      },
      {
        path: 'pedidos',
        name: 'admin-orders',
        component: PlaceholderView,
        meta: {
          title: 'Gestión de Pedidos',
          description: 'Listado de pedidos, cambios de estado con historial y reenvío a paquetería.',
          zone: 'Backoffice',
          issue: 'Issue #24',
        },
      },
      {
        path: 'usuarios',
        name: 'admin-users',
        component: PlaceholderView,
        meta: {
          title: 'Gestión de Usuarios',
          description: 'Consulta, activación y bloqueo de cuentas de clientes.',
          zone: 'Backoffice',
          issue: 'Issue #24',
        },
      },
      {
        path: 'moderacion',
        name: 'admin-moderation',
        component: PlaceholderView,
        meta: {
          title: 'Moderación de Comentarios',
          description: 'Revisión de reseñas de clientes (visible / oculto).',
          zone: 'Backoffice',
          issue: 'Issue #25',
        },
      },
      {
        path: 'api',
        name: 'admin-api',
        component: PlaceholderView,
        meta: {
          title: 'API de Interoperación',
          description: 'Gestión de API Keys acotadas por categorías para sistemas externos.',
          zone: 'Backoffice',
          issue: 'Issue #26',
        },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    const isCatalog = to.name === 'catalog' || to.name === 'catalog-genre'
    if (isCatalog && to.path === from.path && to.query.page === from.query.page) return false
    return { top: 0 }
  },
})

router.beforeEach((to) => {
  const authStore = useAuthStore()

  if (to.meta.requiresAdmin) {
    if (!authStore.isAuthenticated || !authStore.isAdmin) {
      return { name: 'admin-login', query: { redirect: to.fullPath } }
    }
  } else if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }

  if (to.meta.guestOnly && authStore.isAuthenticated) {
    return { name: 'home' }
  }

  return true
})

router.afterEach((to) => {
  const pageTitle = to.meta.title
  document.title = pageTitle ? `${pageTitle} · MODAHUB` : 'MODAHUB — Tienda de Moda Online'
})

export default router
