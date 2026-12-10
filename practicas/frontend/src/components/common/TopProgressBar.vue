<script setup lang="ts">
import { useUiStore } from '@/stores/ui'

const uiStore = useUiStore()
</script>

<template>
  <div
    v-if="uiStore.isLoading"
    class="top-progress"
    role="progressbar"
    aria-label="Cargando datos"
    aria-busy="true"
  >
    <div class="top-progress__bar" />
  </div>
</template>

<style scoped>
.top-progress {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background-color: var(--color-primary-soft);
  z-index: 60;
  overflow: hidden;
}

.top-progress__bar {
  width: 40%;
  height: 100%;
  background-color: var(--color-primary);
  border-radius: var(--radius-full);
  animation: progress-slide 1.1s ease-in-out infinite;
}

@keyframes progress-slide {
  0% {
    transform: translateX(-100%);
  }
  100% {
    transform: translateX(350%);
  }
}
</style>
