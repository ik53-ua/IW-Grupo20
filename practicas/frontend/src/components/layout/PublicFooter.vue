<script setup lang="ts">
import { RouterLink } from 'vue-router'
</script>

<template>
  <footer class="public-footer">
    <div class="public-footer__inner">
      <div class="public-footer__brand">
        <RouterLink to="/" class="public-footer__logo">
          MODA<span class="public-footer__logo-accent">HUB</span>
        </RouterLink>
        <p class="public-footer__desc">
          Tienda en línea de ropa 100% online. Catálogo actualizado por género, tallas y colores con
          envío seguido por paquetería.
        </p>
      </div>

      <div class="public-footer__col">
        <h2 class="public-footer__title">Catálogo</h2>
        <ul class="public-footer__list">
          <li><RouterLink :to="{ name: 'catalog-genre', params: { genero: 'hombre' } }">Hombre</RouterLink></li>
          <li><RouterLink :to="{ name: 'catalog-genre', params: { genero: 'mujer' } }">Mujer</RouterLink></li>
          <li><RouterLink :to="{ name: 'catalog-genre', params: { genero: 'ninos' } }">Niños</RouterLink></li>
          <li><RouterLink :to="{ name: 'catalog-genre', params: { genero: 'ninas' } }">Niñas</RouterLink></li>
        </ul>
      </div>

      <div class="public-footer__col">
        <h2 class="public-footer__title">Mi Cuenta</h2>
        <ul class="public-footer__list">
          <li><RouterLink :to="{ name: 'profile' }">Mi Perfil</RouterLink></li>
          <li><RouterLink :to="{ name: 'orders' }">Mis Pedidos</RouterLink></li>
          <li><RouterLink :to="{ name: 'wishlist' }">Lista de Deseos</RouterLink></li>
          <li><RouterLink :to="{ name: 'cart' }">Carrito de la compra</RouterLink></li>
        </ul>
      </div>

      <div class="public-footer__col">
        <h2 class="public-footer__title">Administración</h2>
        <ul class="public-footer__list">
          <li><RouterLink :to="{ name: 'admin-login' }">Acceso Backoffice</RouterLink></li>
          <li><RouterLink :to="{ name: 'admin-dashboard' }">Panel de Gestión</RouterLink></li>
        </ul>
      </div>
    </div>

    <div class="public-footer__bottom">
      <p class="public-footer__copy">
        © 2026 MODAHUB · Ingeniería Web — Grupo 20 (Universidad de Alicante)
      </p>
    </div>
  </footer>
</template>

<style scoped>
.public-footer {
  margin-block-start: auto;
  background-color: var(--color-surface-card);
  border-block-start: 1px solid var(--color-border);
}

.public-footer__inner {
  max-inline-size: var(--container-max-width);
  margin-inline: auto;
  padding: 40px 24px 32px;
  display: grid;
  grid-template-columns: 2fr repeat(3, minmax(140px, 1fr));
  gap: 32px;
}

.public-footer__logo {
  display: inline-block;
  font-size: 20px;
  font-weight: 800;
  letter-spacing: -0.5px;
  color: var(--color-ink-900);
}

.public-footer__logo-accent {
  color: var(--color-primary);
}

.public-footer__desc {
  margin: 10px 0 0;
  max-inline-size: 320px;
  font-size: 13px;
  line-height: 1.6;
  color: var(--color-ink-500);
}

.public-footer__title {
  margin: 0 0 12px;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: var(--color-ink-900);
}

.public-footer__list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.public-footer__list a {
  font-size: 13px;
  color: var(--color-ink-600);
  transition: color 0.15s ease;
}

.public-footer__list a:hover {
  color: var(--color-primary);
}

.public-footer__bottom {
  border-block-start: 1px solid var(--color-surface-muted);
  padding: 16px 24px;
  text-align: center;
}

.public-footer__copy {
  margin: 0;
  font-size: 12px;
  color: var(--color-ink-500);
}

@media (max-width: 820px) {
  .public-footer__inner {
    grid-template-columns: 1fr 1fr;
    padding: 32px 16px 24px;
    gap: 24px;
  }

  .public-footer__brand {
    grid-column: 1 / -1;
  }
}
</style>
