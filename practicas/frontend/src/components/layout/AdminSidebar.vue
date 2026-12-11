<script setup lang="ts">
import type { Component } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import {
  Code2,
  ExternalLink,
  Gauge,
  LogOut,
  MessageSquare,
  Shirt,
  Star,
  Table2,
  Truck,
  Users,
  X,
} from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'

interface AdminNavItem {
  name: string
  label: string
  icon: Component
}

const ADMIN_NAV_ITEMS: AdminNavItem[] = [
  { name: 'admin-dashboard', label: 'Dashboard', icon: Gauge },
  { name: 'admin-products', label: 'Catálogo Prendas', icon: Shirt },
  { name: 'admin-featured', label: 'Destacados Portada', icon: Star },
  { name: 'admin-aux-tables', label: 'Tablas Accesorias', icon: Table2 },
  { name: 'admin-orders', label: 'Gestión Pedidos', icon: Truck },
  { name: 'admin-users', label: 'Usuarios', icon: Users },
  { name: 'admin-moderation', label: 'Moderación', icon: MessageSquare },
  { name: 'admin-api', label: 'API Interoperación', icon: Code2 },
]

defineProps<{
  open: boolean
}>()

const emit = defineEmits<{
  close: []
}>()

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

async function handleLogout() {
  emit('close')
  await authStore.logout()
  router.push({ name: 'admin-login' })
}
</script>

<template>
  <div
    v-if="open"
    class="sidebar-backdrop"
    aria-hidden="true"
    @click="emit('close')"
  />

  <aside
    id="admin-sidebar"
    class="admin-sidebar"
    :class="{ 'admin-sidebar--open': open }"
    :role="open ? 'dialog' : undefined"
    :aria-modal="open ? 'true' : undefined"
    aria-label="Navegación del panel de administración"
  >
    <div class="admin-sidebar__top">
      <RouterLink :to="{ name: 'admin-dashboard' }" class="admin-logo" @click="emit('close')">
        <Shirt :size="20" class="admin-logo__icon" aria-hidden="true" />
        <span>MODA</span><span class="admin-logo__accent">ADMIN</span>
      </RouterLink>

      <button
        type="button"
        class="admin-sidebar__close"
        aria-label="Cerrar menú lateral"
        @click="emit('close')"
      >
        <X :size="18" aria-hidden="true" />
      </button>
    </div>

    <nav class="admin-nav" aria-label="Secciones del Backoffice">
      <ul class="admin-nav__list">
        <li v-for="item in ADMIN_NAV_ITEMS" :key="item.name">
          <RouterLink
            :to="{ name: item.name }"
            class="admin-nav__link"
            :aria-current="route.name === item.name ? 'page' : undefined"
            @click="emit('close')"
          >
            <component :is="item.icon" :size="16" class="admin-nav__icon" aria-hidden="true" />
            <span>{{ item.label }}</span>
          </RouterLink>
        </li>
      </ul>
    </nav>

    <div class="admin-sidebar__spacer" />

    <RouterLink to="/" class="admin-store-link" @click="emit('close')">
      <ExternalLink :size="14" aria-hidden="true" />
      <span>Volver a la tienda pública</span>
    </RouterLink>

    <div class="admin-user">
      <div class="admin-user__info">
        <p class="admin-user__name">{{ authStore.user?.nombre || 'Grupo 20 Admin' }}</p>
        <p class="admin-user__email">{{ authStore.user?.email || 'admin@modahub.es' }}</p>
      </div>
      <button type="button" class="admin-user__logout" @click="handleLogout">
        <LogOut :size="14" aria-hidden="true" />
        <span>Salir</span>
      </button>
    </div>
  </aside>
</template>

<style scoped>
.sidebar-backdrop {
  display: none;
}

.admin-sidebar {
  inline-size: var(--admin-sidebar-width);
  min-block-size: 100vh;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 24px;
  background-color: var(--color-ink-900);
  color: #ffffff;
  flex-shrink: 0;
}

.admin-sidebar__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.admin-logo {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 20px;
  font-weight: 800;
  line-height: 28px;
  letter-spacing: -0.02em;
  color: #ffffff;
}

.admin-logo__icon,
.admin-logo__accent {
  color: var(--color-primary-light);
}

.admin-sidebar__close {
  display: none;
  align-items: center;
  justify-content: center;
  inline-size: 32px;
  block-size: 32px;
  border: 1px solid var(--color-ink-800);
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--color-ink-300);
  cursor: pointer;
}

.admin-nav__list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.admin-nav__link {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: var(--radius-md);
  font-size: 13px;
  font-weight: 600;
  line-height: 16px;
  color: var(--color-ink-300);
  transition: background-color 0.15s ease, color 0.15s ease;
}

.admin-nav__link:hover {
  background-color: rgba(255, 255, 255, 0.08);
  color: #ffffff;
}

.admin-nav__link[aria-current='page'] {
  background-color: var(--color-primary);
  color: #ffffff;
}

.admin-nav__icon {
  flex-shrink: 0;
}

.admin-sidebar__spacer {
  flex: 1;
}

.admin-store-link {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 10px;
  border-radius: var(--radius-md);
  font-size: 12px;
  font-weight: 600;
  color: var(--color-ink-300);
  background-color: rgba(255, 255, 255, 0.05);
  transition: background-color 0.15s ease, color 0.15s ease;
}

.admin-store-link:hover {
  background-color: rgba(255, 255, 255, 0.1);
  color: #ffffff;
}

.admin-user {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding-block-start: 16px;
  border-block-start: 1px solid var(--color-ink-800);
}

.admin-user__info {
  min-inline-size: 0;
}

.admin-user__name {
  margin: 0;
  font-size: 12px;
  font-weight: 700;
  color: #ffffff;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.admin-user__email {
  margin: 2px 0 0;
  font-size: 11px;
  color: var(--color-ink-300);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.admin-user__logout {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 6px 8px;
  border: none;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--color-primary-light);
  font-size: 11px;
  font-weight: 600;
  cursor: pointer;
  flex-shrink: 0;
}

.admin-user__logout:hover {
  background-color: rgba(129, 140, 248, 0.14);
}

@media (max-width: 899px) {
  .sidebar-backdrop {
    display: block;
    position: fixed;
    inset: 0;
    background-color: rgba(15, 23, 42, 0.55);
    z-index: 40;
  }

  .admin-sidebar {
    position: fixed;
    inset-block: 0;
    inset-inline-start: 0;
    z-index: 50;
    transform: translateX(-100%);
    transition: transform 0.2s ease;
    overflow-y: auto;
  }

  .admin-sidebar--open {
    transform: translateX(0);
  }

  .admin-sidebar__close {
    display: inline-flex;
  }
}

@media (prefers-reduced-motion: reduce) {
  .admin-sidebar {
    transition: none;
  }
}
</style>
