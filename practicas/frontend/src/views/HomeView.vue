<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { ArrowRight, Search, ShieldCheck, Sparkles, UserCheck } from 'lucide-vue-next'
import HealthStatus from '@/components/common/HealthStatus.vue'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'

const router = useRouter()
const authStore = useAuthStore()
const uiStore = useUiStore()

const isDev = import.meta.env.DEV
const heroQuery = ref('')

function submitHeroSearch() {
  const q = heroQuery.value.trim()
  router.push(q ? { name: 'catalog', query: { q } } : { name: 'catalog' })
}

function demoAsClient() {
  authStore.setSession('demo-token-cliente', {
    id: 2,
    nombre: 'Iván Cliente',
    email: 'cliente@modahub.es',
    rol: 'CLIENTE',
  })
  authStore.setCounts({ wishlist: 3, cart: 2 })
}

function demoAsAdmin() {
  authStore.setSession('demo-token-admin', {
    id: 1,
    nombre: 'Grupo 20 Admin',
    email: 'admin@modahub.es',
    rol: 'ADMIN',
  })
  authStore.setCounts({ wishlist: 1, cart: 0 })
}

function triggerDemoLoading() {
  uiStore.startLoading()
  setTimeout(() => uiStore.stopLoading(), 1200)
}

function triggerDemoError() {
  uiStore.setError('Ejemplo de aviso global de error desde el cliente HTTP centralizado.')
}
</script>

<template>
  <section class="hero">
    <div class="hero__inner">
      <span class="hero__pill">Catálogo 100% Online</span>
      <h1 class="hero__title">Encuentra tu estilo con búsqueda inteligente</h1>
      <p class="hero__subtitle">
        Explora prendas de Hombre, Mujer, Niños y Niñas con tallas, colores y stock actualizado al
        instante.
      </p>

      <form class="hero-search" role="search" @submit.prevent="submitHeroSearch">
        <Search :size="18" class="hero-search__icon" aria-hidden="true" />
        <input
          v-model="heroQuery"
          type="search"
          class="hero-search__input"
          placeholder="Buscar por prenda, marca, color o material (ej. cazadora vaquera)..."
          aria-label="Buscador principal del catálogo"
        />
        <button type="submit" class="hero-search__btn">Buscar</button>
      </form>
    </div>
  </section>

  <section class="home-section">
    <div class="home-section__head">
      <div>
        <h2 class="home-section__title">Accesos rápidos del Layout (Issue #9)</h2>
        <p class="home-section__sub">
          Los productos destacados dinámicos se conectarán en la issue #11. Aquí puedes comprobar
          todas las rutas y layouts configurados.
        </p>
      </div>
    </div>

    <div class="quick-grid">
      <RouterLink :to="{ name: 'catalog-genre', params: { genero: 'hombre' } }" class="quick-card">
        <span class="quick-card__tag">Zona Pública</span>
        <h3>Catálogo por Género</h3>
        <p>Prueba el indicador activo en la cabecera y las rutas /catalogo/:genero.</p>
        <span class="quick-card__cta">Ir a Hombre <ArrowRight :size="14" aria-hidden="true" /></span>
      </RouterLink>

      <RouterLink :to="{ name: 'product-detail', params: { id: 1 } }" class="quick-card">
        <span class="quick-card__tag">Zona Pública</span>
        <h3>Ficha de Producto</h3>
        <p>Ruta parametrizada /producto/:id dentro de PublicLayout.</p>
        <span class="quick-card__cta">Ver /producto/1 <ArrowRight :size="14" aria-hidden="true" /></span>
      </RouterLink>

      <RouterLink :to="{ name: 'profile' }" class="quick-card">
        <span class="quick-card__tag">Área Cliente (Guard)</span>
        <h3>Mi Perfil y Pedidos</h3>
        <p>Ruta protegida: si no hay sesión, redirige automáticamente a /login.</p>
        <span class="quick-card__cta">Probar /perfil <ArrowRight :size="14" aria-hidden="true" /></span>
      </RouterLink>

      <RouterLink :to="{ name: 'admin-dashboard' }" class="quick-card">
        <span class="quick-card__tag">Backoffice (Admin Guard)</span>
        <h3>Panel de Administración</h3>
        <p>Layout diferenciado con sidebar oscura de 256px y las 8 secciones de Figma.</p>
        <span class="quick-card__cta">Abrir /admin <ArrowRight :size="14" aria-hidden="true" /></span>
      </RouterLink>
    </div>

    <div v-if="isDev" class="dev-toolbar">
      <div class="dev-toolbar__info">
        <Sparkles :size="16" aria-hidden="true" />
        <span>
          <strong>Comprobación rápida (solo entorno dev):</strong> simula sesión o estados globales
          del cliente HTTP.
        </span>
      </div>
      <div class="dev-toolbar__btns">
        <button type="button" class="dev-btn" @click="demoAsClient">
          <UserCheck :size="14" aria-hidden="true" />
          Sesión Cliente
        </button>
        <button type="button" class="dev-btn dev-btn--primary" @click="demoAsAdmin">
          <ShieldCheck :size="14" aria-hidden="true" />
          Sesión Admin
        </button>
        <button type="button" class="dev-btn" @click="authStore.clearSession()">
          Cerrar sesión
        </button>
        <button type="button" class="dev-btn" @click="triggerDemoLoading">Probar Carga</button>
        <button type="button" class="dev-btn" @click="triggerDemoError">Probar Error</button>
      </div>
    </div>

    <HealthStatus class="home-health" />
  </section>
</template>

<style scoped>
.hero {
  background: linear-gradient(180deg, rgba(238, 242, 255, 0.55) 0%, #ffffff 100%);
  border-block-end: 1px solid var(--color-surface-muted);
  padding: 56px 24px 64px;
}

.hero__inner {
  max-inline-size: 740px;
  margin-inline: auto;
  text-align: center;
}

.hero__pill {
  display: inline-block;
  padding: 4px 14px;
  border-radius: var(--radius-full);
  background-color: var(--color-primary-soft);
  color: var(--color-primary-hover);
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.hero__title {
  margin: 18px 0 12px;
  font-size: clamp(28px, 4vw, 36px);
  font-weight: 800;
  line-height: 1.25;
  letter-spacing: -0.02em;
  color: var(--color-ink-900);
}

.hero__subtitle {
  margin: 0 auto 28px;
  max-inline-size: 540px;
  font-size: 15px;
  color: var(--color-ink-500);
}

.hero-search {
  display: flex;
  align-items: center;
  gap: 10px;
  max-inline-size: 620px;
  margin-inline: auto;
  padding: 6px 6px 6px 16px;
  background-color: var(--color-surface-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
}

.hero-search:focus-within {
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.15);
}

.hero-search__icon {
  color: var(--color-ink-400);
  flex-shrink: 0;
}

.hero-search__input {
  flex: 1;
  min-inline-size: 0;
  border: none;
  outline: none;
  font-size: 14px;
  color: var(--color-ink-900);
  background: transparent;
}

.hero-search__btn {
  padding: 10px 20px;
  border: none;
  border-radius: var(--radius-md);
  background-color: var(--color-primary);
  color: #ffffff;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}

.hero-search__btn:hover {
  background-color: var(--color-primary-hover);
}

.home-section {
  max-inline-size: var(--container-max-width);
  margin-inline: auto;
  padding: 40px 24px 56px;
}

.home-section__head {
  margin-block-end: 24px;
}

.home-section__title {
  margin: 0 0 6px;
  font-size: 20px;
  font-weight: 800;
  color: var(--color-ink-900);
}

.home-section__sub {
  margin: 0;
  font-size: 13px;
  color: var(--color-ink-500);
}

.quick-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 16px;
}

.quick-card {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 20px;
  background-color: var(--color-surface-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
}

.quick-card:hover {
  transform: translateY(-2px);
  border-color: var(--color-primary-light);
  box-shadow: var(--shadow-md);
}

.quick-card__tag {
  align-self: flex-start;
  padding: 3px 9px;
  border-radius: var(--radius-full);
  background-color: var(--color-surface-muted);
  color: var(--color-ink-600);
  font-size: 11px;
  font-weight: 700;
}

.quick-card h3 {
  margin: 4px 0 0;
  font-size: 16px;
  font-weight: 700;
  color: var(--color-ink-900);
}

.quick-card p {
  margin: 0;
  font-size: 13px;
  color: var(--color-ink-500);
  flex: 1;
}

.quick-card__cta {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-block-start: 8px;
  font-size: 13px;
  font-weight: 700;
  color: var(--color-primary);
}

.dev-toolbar {
  margin-block-start: 28px;
  padding: 16px 20px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  background-color: var(--color-primary-tint);
  border: 1px solid var(--color-primary-soft);
  border-radius: var(--radius-lg);
}

.dev-toolbar__info {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: var(--color-primary-hover);
}

.dev-toolbar__btns {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.dev-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 12px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background-color: #ffffff;
  color: var(--color-ink-700);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.dev-btn:hover {
  background-color: var(--color-surface-muted);
}

.dev-btn--primary {
  background-color: var(--color-primary);
  border-color: var(--color-primary);
  color: #ffffff;
}

.dev-btn--primary:hover {
  background-color: var(--color-primary-hover);
}

.home-health {
  margin-block-start: 28px;
}

@media (max-width: 640px) {
  .hero {
    padding: 36px 16px 44px;
  }

  .home-section {
    padding: 28px 16px 44px;
  }
}
</style>
