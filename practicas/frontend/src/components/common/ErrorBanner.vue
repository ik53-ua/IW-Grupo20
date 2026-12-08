<script setup lang="ts">
import { AlertCircle, X } from 'lucide-vue-next'

defineProps<{
  message: string
  dismissible?: boolean
}>()

const emit = defineEmits<{
  dismiss: []
}>()
</script>

<template>
  <div class="error-banner" role="alert">
    <div class="error-banner__content">
      <AlertCircle :size="18" class="error-banner__icon" aria-hidden="true" />
      <p class="error-banner__text">{{ message }}</p>
    </div>
    <div class="error-banner__actions">
      <slot name="action" />
      <button
        v-if="dismissible"
        type="button"
        class="error-banner__close"
        aria-label="Cerrar aviso de error"
        @click="emit('dismiss')"
      >
        <X :size="16" aria-hidden="true" />
      </button>
    </div>
  </div>
</template>

<style scoped>
.error-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 16px;
  border-radius: var(--radius-md);
  background-color: var(--color-danger-bg);
  border: 1px solid #fecaca;
  color: var(--color-danger);
}

.error-banner__content {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.error-banner__icon {
  flex-shrink: 0;
}

.error-banner__text {
  margin: 0;
  font-size: 13px;
  font-weight: 600;
  line-height: 1.4;
}

.error-banner__actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.error-banner__close {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border: none;
  border-radius: var(--radius-sm);
  background: transparent;
  color: inherit;
  cursor: pointer;
}

.error-banner__close:hover {
  background-color: rgba(220, 38, 38, 0.1);
}
</style>
