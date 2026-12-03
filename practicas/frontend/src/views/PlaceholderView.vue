<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { ArrowLeft, Layers } from 'lucide-vue-next'

const route = useRoute()

const title = computed(() => (route.meta.title as string) || 'Vista en construcción')
const description = computed(
  () =>
    (route.meta.description as string) ||
    'Esta pantalla forma parte del mapa de rutas de MODAHUB y se implementará en su issue correspondiente.',
)
const issue = computed(() => (route.meta.issue as string) || '')
const zone = computed(() => (route.meta.zone as string) || 'Zona Pública')
</script>

<template>
  <section class="placeholder-page">
    <div class="placeholder-card">
      <div class="placeholder-card__meta">
        <span class="placeholder-badge">{{ zone }}</span>
        <span v-if="issue" class="placeholder-issue">{{ issue }}</span>
      </div>

      <h1 class="placeholder-card__title">{{ title }}</h1>
      <p class="placeholder-card__desc">{{ description }}</p>

      <div class="placeholder-card__info">
        <Layers :size="15" aria-hidden="true" />
        <span>Ruta activa: <code>{{ route.fullPath }}</code></span>
      </div>

      <RouterLink to="/" class="placeholder-card__back">
        <ArrowLeft :size="15" aria-hidden="true" />
        <span>Volver a la portada</span>
      </RouterLink>
    </div>
  </section>
</template>

<style scoped>
.placeholder-page {
  max-inline-size: var(--container-max-width);
  margin-inline: auto;
  padding: 40px 24px;
}

.placeholder-card {
  max-inline-size: 680px;
  padding: 28px;
  background-color: var(--color-surface-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
}

.placeholder-card__meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-block-end: 14px;
}

.placeholder-badge {
  padding: 4px 10px;
  border-radius: var(--radius-full);
  background-color: var(--color-primary-soft);
  color: var(--color-primary-hover);
  font-size: 11px;
  font-weight: 700;
}

.placeholder-issue {
  padding: 4px 10px;
  border-radius: var(--radius-xs);
  background-color: var(--color-surface-muted);
  color: var(--color-ink-600);
  font-size: 11px;
  font-weight: 600;
}

.placeholder-card__title {
  margin: 0 0 8px;
  font-size: 22px;
  font-weight: 800;
  color: var(--color-ink-900);
}

.placeholder-card__desc {
  margin: 0 0 18px;
  font-size: 14px;
  color: var(--color-ink-500);
}

.placeholder-card__info {
  display: flex;
  inline-size: fit-content;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  margin-block-end: 20px;
  border-radius: var(--radius-md);
  background-color: var(--color-surface-canvas);
  border: 1px solid var(--color-border);
  color: var(--color-ink-600);
  font-size: 12px;
}

.placeholder-card__info code {
  font-weight: 700;
  color: var(--color-primary);
}

.placeholder-card__back {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  color: var(--color-primary);
}

.placeholder-card__back:hover {
  color: var(--color-primary-hover);
}
</style>
