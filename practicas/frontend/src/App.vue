<script setup lang="ts">
import { RouterView } from 'vue-router'
import TopProgressBar from '@/components/common/TopProgressBar.vue'
import ErrorBanner from '@/components/common/ErrorBanner.vue'
import { useUiStore } from '@/stores/ui'

const uiStore = useUiStore()
</script>

<template>
  <TopProgressBar />
  <div v-if="uiStore.globalError" class="global-error-host">
    <ErrorBanner
      :message="uiStore.globalError.message"
      dismissible
      @dismiss="uiStore.clearError"
    />
  </div>
  <RouterView />
</template>

<style scoped>
.global-error-host {
  position: fixed;
  top: 12px;
  left: 50%;
  transform: translateX(-50%);
  width: min(640px, calc(100% - 32px));
  z-index: 55;
  box-shadow: var(--shadow-lg);
}
</style>
