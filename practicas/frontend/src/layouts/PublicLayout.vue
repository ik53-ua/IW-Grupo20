<script setup lang="ts">
import { RouterView } from 'vue-router'
</script>

<template>
  <div class="public-layout">
    <main class="public-layout__main">
      <RouterView />
    </main>
  </div>
</template>

<style scoped>
.public-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: var(--color-surface-canvas);
}

.public-layout__main {
  flex: 1;
}
</style>
