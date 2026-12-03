<script setup lang="ts">
import { RouterLink } from 'vue-router'
import { ArrowLeft } from 'lucide-vue-next'
</script>

<template>
  <section class="not-found">
    <div class="not-found__card">
      <span class="not-found__code">404</span>
      <h1 class="not-found__title">Página no encontrada</h1>
      <p class="not-found__text">
        La dirección que buscas no existe o ha sido movida dentro del catálogo de MODAHUB.
      </p>
      <RouterLink to="/" class="not-found__btn">
        <ArrowLeft :size="16" aria-hidden="true" />
        <span>Volver al inicio</span>
      </RouterLink>
    </div>
  </section>
</template>

<style scoped>
.not-found {
  max-inline-size: var(--container-max-width);
  margin-inline: auto;
  padding: 64px 24px;
  display: grid;
  place-items: center;
}

.not-found__card {
  max-inline-size: 460px;
  text-align: center;
  padding: 36px 28px;
  background-color: var(--color-surface-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-sm);
}

.not-found__code {
  display: inline-block;
  padding: 4px 12px;
  border-radius: var(--radius-full);
  background-color: var(--color-primary-soft);
  color: var(--color-primary-hover);
  font-size: 12px;
  font-weight: 800;
}

.not-found__title {
  margin: 14px 0 8px;
  font-size: 24px;
  font-weight: 800;
  color: var(--color-ink-900);
}

.not-found__text {
  margin: 0 0 22px;
  font-size: 14px;
  color: var(--color-ink-500);
}

.not-found__btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  border-radius: var(--radius-md);
  background-color: var(--color-primary);
  color: #ffffff;
  font-size: 13px;
  font-weight: 600;
}

.not-found__btn:hover {
  background-color: var(--color-primary-hover);
}
</style>
