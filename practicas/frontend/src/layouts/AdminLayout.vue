<script setup lang="ts">
import { RouterView } from 'vue-router'
</script>

<template>
  <div class="admin-layout">
    <main class="admin-layout__content">
      <RouterView />
    </main>
  </div>
</template>

<style scoped>
.admin-layout {
  min-height: 100vh;
  display: flex;
  background-color: var(--color-surface-canvas);
}

.admin-layout__content {
  flex: 1;
  min-width: 0;
}
</style>
