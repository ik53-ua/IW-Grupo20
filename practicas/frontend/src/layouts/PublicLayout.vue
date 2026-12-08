<script setup lang="ts">
import { RouterView } from 'vue-router'
import PublicHeader from '@/components/layout/PublicHeader.vue'
import PublicFooter from '@/components/layout/PublicFooter.vue'
</script>

<template>
  <div class="public-layout">
    <PublicHeader />
    <main id="main-content" class="public-layout__main">
      <RouterView />
    </main>
    <PublicFooter />
  </div>
</template>

<style scoped>
.public-layout {
  min-block-size: 100vh;
  display: flex;
  flex-direction: column;
  background-color: var(--color-surface-canvas);
}

.public-layout__main {
  flex: 1;
}
</style>
