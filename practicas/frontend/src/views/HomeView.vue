<script setup lang="ts">
// Vista inicial del esqueleto — se ampliará en las issues #9 y #11
</script>

<template>
  <section class="skeleton-home">
    <div class="skeleton-home__card">
      <span class="skeleton-home__badge">ESQUELETO FRONTEND · GRUPO 20</span>
      <h1 class="skeleton-home__logo">
        MODA<span class="skeleton-home__logo-accent">HUB</span>
      </h1>
      <p class="skeleton-home__subtitle">
        Base inicial en Vue 3 + Vite + TypeScript con tokens de diseño extraídos de Figma.
      </p>
    </div>
  </section>
</template>

<style scoped>
.skeleton-home {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 24px;
  background: linear-gradient(180deg, rgba(238, 242, 255, 0.5) 0%, #ffffff 100%);
}

.skeleton-home__card {
  max-width: 520px;
  width: 100%;
  padding: 36px 32px;
  text-align: center;
  background: var(--color-surface-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
}

.skeleton-home__badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: var(--radius-full);
  background: var(--color-primary-soft);
  color: var(--color-primary-hover);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.04em;
}

.skeleton-home__logo {
  margin: 16px 0 8px;
  font-size: 36px;
  font-weight: 800;
  letter-spacing: -0.03em;
  color: var(--color-ink-900);
}

.skeleton-home__logo-accent {
  color: var(--color-primary);
}

.skeleton-home__subtitle {
  margin: 0;
  color: var(--color-ink-500);
  font-size: 14px;
}
</style>
