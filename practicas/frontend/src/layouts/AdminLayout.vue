<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { RouterView, useRoute } from 'vue-router'
import { Menu } from 'lucide-vue-next'
import AdminSidebar from '@/components/layout/AdminSidebar.vue'

const route = useRoute()
const isSidebarOpen = ref(false)
const menuBtnRef = ref<HTMLButtonElement | null>(null)

function closeSidebar() {
  if (!isSidebarOpen.value) return
  isSidebarOpen.value = false
  menuBtnRef.value?.focus()
}

function handleKeydown(event: KeyboardEvent) {
  if (event.key === 'Escape' && isSidebarOpen.value) {
    closeSidebar()
  }
}

watch(
  () => route.fullPath,
  () => {
    isSidebarOpen.value = false
  },
)

onMounted(() => {
  document.addEventListener('keydown', handleKeydown)
})

onBeforeUnmount(() => {
  document.removeEventListener('keydown', handleKeydown)
})
</script>

<template>
  <div class="admin-layout">
    <AdminSidebar :open="isSidebarOpen" @close="closeSidebar" />

    <div class="admin-layout__shell" :inert="isSidebarOpen || undefined">
      <header class="admin-topbar">
        <button
          ref="menuBtnRef"
          type="button"
          class="admin-topbar__menu"
          aria-label="Abrir menú de administración"
          :aria-expanded="isSidebarOpen"
          aria-controls="admin-sidebar"
          @click="isSidebarOpen = true"
        >
          <Menu :size="20" aria-hidden="true" />
        </button>

        <div class="admin-topbar__title">
          <span class="admin-topbar__badge">Panel Administración</span>
          <span v-if="route.meta.title" class="admin-topbar__route">{{ route.meta.title }}</span>
        </div>
      </header>

      <main id="admin-main-content" class="admin-layout__content">
        <RouterView />
      </main>
    </div>
  </div>
</template>

<style scoped>
.admin-layout {
  min-block-size: 100vh;
  display: flex;
  background-color: var(--color-surface-canvas);
}

.admin-layout__shell {
  flex: 1;
  min-inline-size: 0;
  display: flex;
  flex-direction: column;
}

.admin-topbar {
  position: sticky;
  inset-block-start: 0;
  z-index: 20;
  block-size: 56px;
  padding-inline: 24px;
  display: flex;
  align-items: center;
  gap: 14px;
  background-color: var(--color-surface-card);
  border-block-end: 1px solid var(--color-border);
}

.admin-topbar__menu {
  display: none;
  align-items: center;
  justify-content: center;
  inline-size: 38px;
  block-size: 38px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background-color: var(--color-surface-card);
  color: var(--color-ink-700);
  cursor: pointer;
}

.admin-topbar__title {
  display: flex;
  align-items: center;
  gap: 10px;
  min-inline-size: 0;
}

.admin-topbar__badge {
  padding: 4px 10px;
  border-radius: var(--radius-xs);
  background-color: var(--color-border);
  color: var(--color-ink-600);
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}

.admin-topbar__route {
  font-size: 15px;
  font-weight: 700;
  color: var(--color-ink-900);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.admin-layout__content {
  flex: 1;
  padding: 28px 32px;
}

@media (max-width: 1023px) {
  .admin-topbar {
    padding-inline: 16px;
  }

  .admin-topbar__menu {
    display: inline-flex;
  }

  .admin-layout__content {
    padding: 20px 16px;
  }
}
</style>
