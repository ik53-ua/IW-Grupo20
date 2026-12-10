<script setup lang="ts">
withDefaults(
  defineProps<{
    label?: string
    size?: 'sm' | 'md' | 'lg'
  }>(),
  {
    label: 'Cargando...',
    size: 'md',
  },
)
</script>

<template>
  <div class="spinner-wrap" role="status" aria-live="polite">
    <span class="spinner" :class="`spinner--${size}`" aria-hidden="true" />
    <span v-if="label" class="spinner-wrap__label">{{ label }}</span>
  </div>
</template>

<style scoped>
.spinner-wrap {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: var(--color-ink-600);
  font-size: 13px;
  font-weight: 500;
}

.spinner {
  border-radius: var(--radius-full);
  border-style: solid;
  border-color: var(--color-primary-soft);
  border-top-color: var(--color-primary);
  animation: spin 0.75s linear infinite;
}

.spinner--sm {
  width: 16px;
  height: 16px;
  border-width: 2px;
}

.spinner--md {
  width: 24px;
  height: 24px;
  border-width: 3px;
}

.spinner--lg {
  width: 36px;
  height: 36px;
  border-width: 3px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
