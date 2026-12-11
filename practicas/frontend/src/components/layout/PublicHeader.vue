<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import {
  Heart,
  LogOut,
  Menu,
  Package,
  Search,
  ShieldCheck,
  ShoppingCart,
  User,
  X,
} from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import type { NavGenre } from '@/types'

const GENRES: NavGenre[] = [
  { slug: 'hombre', label: 'Hombre' },
  { slug: 'mujer', label: 'Mujer' },
  { slug: 'ninos', label: 'Niños' },
  { slug: 'ninas', label: 'Niñas' },
]

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const searchQuery = ref(typeof route.query.q === 'string' ? route.query.q : '')
const mobileDialogRef = ref<HTMLDialogElement | null>(null)
const isMobileMenuOpen = ref(false)
const isAccountMenuOpen = ref(false)

const activeGenre = computed(() => {
  const param = route.params.genero
  return typeof param === 'string' ? param.toLowerCase() : ''
})

watch(
  () => route.query.q,
  (val) => {
    searchQuery.value = typeof val === 'string' ? val : ''
  },
)

watch(
  () => route.fullPath,
  () => {
    closeMobileMenu()
    isAccountMenuOpen.value = false
  },
)

function submitSearch() {
  const q = searchQuery.value.trim()
  router.push(q ? { name: 'catalog', query: { q } } : { name: 'catalog' })
  closeMobileMenu()
}

function openMobileMenu() {
  if (!mobileDialogRef.value) return
  if (!mobileDialogRef.value.open) {
    mobileDialogRef.value.showModal()
  }
  isMobileMenuOpen.value = true
}

function closeMobileMenu() {
  if (mobileDialogRef.value?.open) {
    mobileDialogRef.value.close()
  }
  isMobileMenuOpen.value = false
}

function onDialogBackdropClick(event: MouseEvent) {
  if (event.target === mobileDialogRef.value) {
    closeMobileMenu()
  }
}

async function handleLogout() {
  isAccountMenuOpen.value = false
  closeMobileMenu()
  await authStore.logout()
  router.push({ name: 'home' })
}
</script>

<template>
  <a class="skip-link" href="#main-content">Saltar al contenido principal</a>

  <header class="public-header">
    <div class="public-header__inner">
      <div class="public-header__left">
        <RouterLink to="/" class="brand-logo" aria-label="MODAHUB Inicio">
          MODA<span class="brand-logo__accent">HUB</span>
        </RouterLink>

        <nav class="genre-nav" aria-label="Categorías por género">
          <ul class="genre-nav__list">
            <li v-for="genre in GENRES" :key="genre.slug" class="genre-nav__item">
              <RouterLink
                :to="{ name: 'catalog-genre', params: { genero: genre.slug } }"
                class="genre-nav__link"
                :aria-current="activeGenre === genre.slug ? 'page' : undefined"
              >
                {{ genre.label }}
              </RouterLink>
            </li>
          </ul>
        </nav>
      </div>

      <form class="header-search" role="search" @submit.prevent="submitSearch">
        <Search :size="15" class="header-search__icon" aria-hidden="true" />
        <input
          v-model="searchQuery"
          type="search"
          class="header-search__input"
          placeholder="Buscar prendas, marcas..."
          aria-label="Buscar en el catálogo"
        />
      </form>

      <div class="public-header__actions">
        <RouterLink
          :to="{ name: 'wishlist' }"
          class="header-action"
          :aria-current="route.name === 'wishlist' ? 'page' : undefined"
        >
          <Heart :size="16" aria-hidden="true" />
          <span class="header-action__text">Deseos ({{ authStore.wishlistCount }})</span>
        </RouterLink>

        <RouterLink
          :to="{ name: 'cart' }"
          class="header-action header-action--cart"
          :aria-current="route.name === 'cart' ? 'page' : undefined"
        >
          <ShoppingCart :size="16" aria-hidden="true" />
          <span class="header-action__text">Carrito</span>
          <span class="cart-badge" aria-label="Artículos en el carrito">
            {{ authStore.cartCount }}
          </span>
        </RouterLink>

        <template v-if="!authStore.isAuthenticated">
          <RouterLink :to="{ name: 'login' }" class="auth-cta">
            <User :size="14" aria-hidden="true" />
            <span>Iniciar Sesión</span>
          </RouterLink>
        </template>

        <div v-else class="account-menu">
          <button
            type="button"
            class="auth-cta"
            :aria-expanded="isAccountMenuOpen"
            aria-controls="account-dropdown"
            @click="isAccountMenuOpen = !isAccountMenuOpen"
          >
            <User :size="14" aria-hidden="true" />
            <span>{{ authStore.user?.nombre || 'Mi Cuenta' }}</span>
          </button>

          <ul v-if="isAccountMenuOpen" id="account-dropdown" class="account-dropdown">
            <li>
              <RouterLink :to="{ name: 'profile' }" class="account-dropdown__link">
                <User :size="14" aria-hidden="true" />
                <span>Mi Perfil</span>
              </RouterLink>
            </li>
            <li>
              <RouterLink :to="{ name: 'orders' }" class="account-dropdown__link">
                <Package :size="14" aria-hidden="true" />
                <span>Mis Pedidos</span>
              </RouterLink>
            </li>
            <li v-if="authStore.isAdmin">
              <RouterLink :to="{ name: 'admin-dashboard' }" class="account-dropdown__link">
                <ShieldCheck :size="14" aria-hidden="true" />
                <span>Panel Admin</span>
              </RouterLink>
            </li>
            <li class="account-dropdown__divider" />
            <li>
              <button
                type="button"
                class="account-dropdown__link account-dropdown__link--danger"
                @click="handleLogout"
              >
                <LogOut :size="14" aria-hidden="true" />
                <span>Cerrar sesión</span>
              </button>
            </li>
          </ul>
        </div>

        <button
          type="button"
          class="mobile-trigger"
          aria-label="Abrir menú de navegación"
          :aria-expanded="isMobileMenuOpen"
          aria-controls="mobile-nav-drawer"
          @click="openMobileMenu"
        >
          <Menu :size="20" aria-hidden="true" />
        </button>
      </div>
    </div>
  </header>

  <dialog
    id="mobile-nav-drawer"
    ref="mobileDialogRef"
    class="mobile-drawer"
    aria-label="Menú de navegación móvil"
    @click="onDialogBackdropClick"
    @close="isMobileMenuOpen = false"
  >
    <div class="mobile-drawer__sheet">
      <div class="mobile-drawer__head">
        <RouterLink to="/" class="brand-logo brand-logo--sm" @click="closeMobileMenu">
          MODA<span class="brand-logo__accent">HUB</span>
        </RouterLink>
        <button
          type="button"
          class="mobile-drawer__close"
          aria-label="Cerrar menú"
          autofocus
          @click="closeMobileMenu"
        >
          <X :size="20" aria-hidden="true" />
        </button>
      </div>

      <form class="mobile-drawer__search" role="search" @submit.prevent="submitSearch">
        <Search :size="16" class="header-search__icon" aria-hidden="true" />
        <input
          v-model="searchQuery"
          type="search"
          class="header-search__input"
          placeholder="Buscar prendas, marcas..."
          aria-label="Buscar en el catálogo"
        />
      </form>

      <nav class="mobile-drawer__nav" aria-label="Navegación móvil">
        <p class="mobile-drawer__section-title">Catálogo</p>
        <ul class="mobile-drawer__list">
          <li>
            <RouterLink
              :to="{ name: 'catalog' }"
              class="mobile-drawer__link"
              :aria-current="route.name === 'catalog' ? 'page' : undefined"
            >
              Ver todo el catálogo
            </RouterLink>
          </li>
          <li v-for="genre in GENRES" :key="genre.slug">
            <RouterLink
              :to="{ name: 'catalog-genre', params: { genero: genre.slug } }"
              class="mobile-drawer__link"
              :aria-current="activeGenre === genre.slug ? 'page' : undefined"
            >
              {{ genre.label }}
            </RouterLink>
          </li>
        </ul>

        <p class="mobile-drawer__section-title">Mi espacio</p>
        <ul class="mobile-drawer__list">
          <li>
            <RouterLink :to="{ name: 'wishlist' }" class="mobile-drawer__link">
              <Heart :size="16" aria-hidden="true" />
              <span>Deseos ({{ authStore.wishlistCount }})</span>
            </RouterLink>
          </li>
          <li>
            <RouterLink :to="{ name: 'cart' }" class="mobile-drawer__link">
              <ShoppingCart :size="16" aria-hidden="true" />
              <span>Carrito ({{ authStore.cartCount }})</span>
            </RouterLink>
          </li>
          <template v-if="authStore.isAuthenticated">
            <li>
              <RouterLink :to="{ name: 'orders' }" class="mobile-drawer__link">
                <Package :size="16" aria-hidden="true" />
                <span>Mis Pedidos</span>
              </RouterLink>
            </li>
            <li>
              <RouterLink :to="{ name: 'profile' }" class="mobile-drawer__link">
                <User :size="16" aria-hidden="true" />
                <span>Mi Perfil</span>
              </RouterLink>
            </li>
            <li v-if="authStore.isAdmin">
              <RouterLink :to="{ name: 'admin-dashboard' }" class="mobile-drawer__link">
                <ShieldCheck :size="16" aria-hidden="true" />
                <span>Panel Admin</span>
              </RouterLink>
            </li>
          </template>
        </ul>
      </nav>

      <div class="mobile-drawer__footer">
        <RouterLink
          v-if="!authStore.isAuthenticated"
          :to="{ name: 'login' }"
          class="auth-cta auth-cta--full"
        >
          <User :size="15" aria-hidden="true" />
          <span>Iniciar Sesión</span>
        </RouterLink>
        <button
          v-else
          type="button"
          class="auth-cta auth-cta--full auth-cta--outline"
          @click="handleLogout"
        >
          <LogOut :size="15" aria-hidden="true" />
          <span>Cerrar sesión</span>
        </button>
      </div>
    </div>
  </dialog>
</template>

<style scoped>
.skip-link {
  position: absolute;
  inset-block-start: -100px;
  inset-inline-start: 16px;
  z-index: 100;
  padding: 8px 14px;
  background: var(--color-ink-900);
  color: #ffffff;
  border-radius: var(--radius-md);
  font-size: 13px;
  font-weight: 600;
}

.skip-link:focus {
  inset-block-start: 12px;
}

.public-header {
  position: sticky;
  inset-block-start: 0;
  z-index: 30;
  block-size: var(--header-height);
  background-color: var(--color-surface-card);
  border-block-end: 1px solid var(--color-border);
}

.public-header__inner {
  max-inline-size: var(--container-max-width);
  block-size: 100%;
  margin-inline: auto;
  padding-inline: 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.public-header__left {
  display: flex;
  align-items: center;
  gap: 28px;
  min-inline-size: 0;
}

.brand-logo {
  display: inline-flex;
  align-items: center;
  font-size: 24px;
  font-weight: 800;
  line-height: 32px;
  letter-spacing: -0.6px;
  color: var(--color-ink-900);
  flex-shrink: 0;
}

.brand-logo--sm {
  font-size: 20px;
}

.brand-logo__accent {
  color: var(--color-primary);
}

.genre-nav__list {
  display: flex;
  align-items: center;
  gap: 22px;
  list-style: none;
  margin: 0;
  padding: 0;
}

.genre-nav__link {
  display: inline-flex;
  align-items: center;
  block-size: var(--header-height);
  font-size: 14px;
  font-weight: 600;
  color: var(--color-ink-600);
  border-block-end: 2px solid transparent;
  transition: color 0.15s ease, border-color 0.15s ease;
  white-space: nowrap;
}

.genre-nav__link:hover {
  color: var(--color-ink-900);
}

.genre-nav__link[aria-current='page'] {
  color: var(--color-primary);
  border-block-end-color: var(--color-primary);
}

.header-search {
  position: relative;
  flex: 1;
  max-inline-size: 320px;
  min-inline-size: 160px;
}

.header-search__icon {
  position: absolute;
  inset-inline-start: 12px;
  inset-block-start: 50%;
  transform: translateY(-50%);
  color: var(--color-ink-400);
  pointer-events: none;
}

.header-search__input {
  inline-size: 100%;
  block-size: 36px;
  padding-inline: 36px 12px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background-color: var(--color-surface-canvas);
  color: var(--color-ink-900);
  font-size: 13px;
  transition: border-color 0.15s ease, box-shadow 0.15s ease, background-color 0.15s ease;
}

.header-search__input::placeholder {
  color: var(--color-ink-400);
}

.header-search__input:focus {
  outline: none;
  background-color: var(--color-surface-card);
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.15);
}

.public-header__actions {
  display: flex;
  align-items: center;
  gap: 18px;
  flex-shrink: 0;
}

.header-action {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  font-weight: 500;
  color: var(--color-ink-600);
  white-space: nowrap;
  transition: color 0.15s ease;
}

.header-action:hover,
.header-action[aria-current='page'] {
  color: var(--color-primary);
}

.cart-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-inline-size: 18px;
  block-size: 18px;
  padding-inline: 5px;
  border-radius: var(--radius-full);
  background-color: var(--color-primary);
  color: #ffffff;
  font-size: 10px;
  font-weight: 700;
  line-height: 1;
}

.auth-cta {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  block-size: 34px;
  padding-inline: 14px;
  border: 1px solid transparent;
  border-radius: var(--radius-md);
  background-color: var(--color-ink-900);
  color: #ffffff;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: background-color 0.15s ease;
}

.auth-cta:hover {
  background-color: var(--color-ink-800);
}

.auth-cta--full {
  inline-size: 100%;
  block-size: 40px;
  font-size: 13px;
}

.auth-cta--outline {
  background-color: transparent;
  border-color: var(--color-border);
  color: var(--color-ink-700);
}

.auth-cta--outline:hover {
  background-color: var(--color-surface-muted);
}

.account-menu {
  position: relative;
}

.account-dropdown {
  position: absolute;
  inset-inline-end: 0;
  inset-block-start: calc(100% + 8px);
  min-inline-size: 190px;
  margin: 0;
  padding: 6px;
  list-style: none;
  background-color: var(--color-surface-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  z-index: 40;
}

.account-dropdown__link {
  display: flex;
  align-items: center;
  gap: 8px;
  inline-size: 100%;
  padding: 8px 10px;
  border: none;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--color-ink-700);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  text-align: start;
}

.account-dropdown__link:hover {
  background-color: var(--color-surface-muted);
  color: var(--color-ink-900);
}

.account-dropdown__link--danger {
  color: var(--color-danger);
}

.account-dropdown__link--danger:hover {
  background-color: var(--color-danger-bg);
  color: var(--color-danger);
}

.account-dropdown__divider {
  block-size: 1px;
  margin-block: 4px;
  background-color: var(--color-border);
}

.mobile-trigger {
  display: none;
  align-items: center;
  justify-content: center;
  inline-size: 40px;
  block-size: 40px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background-color: var(--color-surface-card);
  color: var(--color-ink-700);
  cursor: pointer;
}

.mobile-drawer {
  inset: 0;
  inline-size: auto;
  block-size: auto;
  max-inline-size: none;
  max-block-size: none;
  margin: 0;
  padding: 0;
  border: 0;
  background: transparent;
}

.mobile-drawer::backdrop {
  background-color: rgba(15, 23, 42, 0.5);
}

.mobile-drawer__sheet {
  inline-size: min(320px, 85dvw);
  block-size: 100svh;
  margin-inline-start: auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 18px;
  background-color: var(--color-surface-card);
  box-shadow: var(--shadow-lg);
  overflow-y: auto;
}

.mobile-drawer__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.mobile-drawer__close {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  inline-size: 36px;
  block-size: 36px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--color-ink-700);
  cursor: pointer;
}

.mobile-drawer__search {
  position: relative;
}

.mobile-drawer__nav {
  flex: 1;
}

.mobile-drawer__section-title {
  margin: 12px 0 6px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--color-ink-400);
}

.mobile-drawer__list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.mobile-drawer__link {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: var(--radius-md);
  font-size: 14px;
  font-weight: 600;
  color: var(--color-ink-700);
}

.mobile-drawer__link:hover {
  background-color: var(--color-surface-muted);
}

.mobile-drawer__link[aria-current='page'] {
  background-color: var(--color-primary-tint);
  color: var(--color-primary);
}

.mobile-drawer__footer {
  padding-block-start: 14px;
  border-block-start: 1px solid var(--color-border);
}

@media (max-width: 1024px) {
  .header-search {
    max-inline-size: 220px;
  }

  .header-action__text {
    display: none;
  }
}

@media (max-width: 820px) {
  .public-header__inner {
    padding-inline: 16px;
    gap: 12px;
  }

  .genre-nav,
  .header-search,
  .auth-cta:not(.auth-cta--full),
  .account-menu {
    display: none;
  }

  .mobile-trigger {
    display: inline-flex;
  }
}
</style>
