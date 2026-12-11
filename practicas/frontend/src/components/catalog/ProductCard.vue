<script setup lang="ts">
import { computed, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { Heart, ImageOff } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import type { CatalogProduct } from '@/types/catalog'

const props = defineProps<{
  product: CatalogProduct
  compact?: boolean
}>()

const router = useRouter()
const authStore = useAuthStore()

const isFavorite = ref(false)
const hasImageError = ref(false)

const formattedPrice = computed(() => {
  const numeric = Number(props.product.precio)
  if (Number.isNaN(numeric)) return `${props.product.precio} €`
  return new Intl.NumberFormat('es-ES', {
    style: 'currency',
    currency: 'EUR',
  }).format(numeric)
})

const productRoute = computed(() => ({
  name: 'product-detail',
  params: { id: props.product.id },
}))

function handleWishlistClick() {
  if (!authStore.isAuthenticated) {
    router.push({
      name: 'login',
      query: { redirect: `/producto/${props.product.id}` },
    })
    return
  }
  isFavorite.value = !isFavorite.value
}
</script>

<template>
  <article class="product-card" :class="{ 'product-card--compact': compact }">
    <div class="product-card__media">
      <RouterLink :to="productRoute" class="product-card__media-link" :aria-label="`Ver ${product.nombre}`">
        <img
          v-if="product.foto_principal && !hasImageError"
          :src="product.foto_principal"
          :alt="product.nombre"
          class="product-card__img"
          loading="lazy"
          decoding="async"
          @error="hasImageError = true"
        />
        <div v-else class="product-card__fallback" aria-hidden="true">
          <ImageOff :size="28" />
          <span>Sin imagen</span>
        </div>
      </RouterLink>

      <span class="product-card__gender">{{ product.genero.nombre }}</span>

      <span v-if="!product.en_stock" class="product-card__stock-badge">Agotado</span>

      <button
        type="button"
        class="product-card__wishlist"
        :class="{ 'product-card__wishlist--active': isFavorite }"
        :aria-pressed="isFavorite"
        :aria-label="isFavorite ? `Quitar ${product.nombre} de deseos` : `Añadir ${product.nombre} a deseos`"
        @click="handleWishlistClick"
      >
        <Heart :size="16" :fill="isFavorite ? 'currentColor' : 'none'" aria-hidden="true" />
      </button>
    </div>

    <div class="product-card__body">
      <p class="product-card__meta">
        Ref: #{{ product.referencia }} • {{ product.marca.nombre }}
      </p>

      <h3 class="product-card__title">
        <RouterLink :to="productRoute" class="product-card__title-link">
          {{ product.nombre }}
        </RouterLink>
      </h3>

      <p v-if="!compact" class="product-card__desc">{{ product.descripcion_corta }}</p>

      <div class="product-card__footer">
        <div class="product-card__price-group">
          <span class="product-card__price">{{ formattedPrice }}</span>
          <span v-if="product.iva_incluido" class="product-card__tax">IVA incl.</span>
        </div>

        <RouterLink :to="productRoute" class="product-card__cta">
          Ver Detalle
        </RouterLink>
      </div>
    </div>
  </article>
</template>

<style scoped>
.product-card {
  display: flex;
  flex-direction: column;
  background-color: var(--color-surface-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
  transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
}

.product-card:hover {
  transform: translateY(-2px);
  border-color: var(--color-primary-light);
  box-shadow: var(--shadow-md);
}

.product-card__media {
  position: relative;
  block-size: 240px;
  background-color: var(--color-surface-muted);
  overflow: hidden;
}

.product-card__media-link {
  display: block;
  inline-size: 100%;
  block-size: 100%;
}

.product-card__img {
  display: block;
  inline-size: 100%;
  block-size: 100%;
  object-fit: cover;
  transition: transform 0.25s ease;
}

.product-card:hover .product-card__img {
  transform: scale(1.03);
}

.product-card__fallback {
  inline-size: 100%;
  block-size: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  color: var(--color-ink-400);
  font-size: 12px;
  font-weight: 500;
}

.product-card__gender {
  position: absolute;
  inset-block-start: 12px;
  inset-inline-start: 12px;
  padding: 3px 8px;
  border-radius: var(--radius-xs);
  background-color: var(--color-ink-900);
  color: #ffffff;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  line-height: 1.3;
}

.product-card__stock-badge {
  position: absolute;
  inset-block-end: 12px;
  inset-inline-start: 12px;
  padding: 3px 8px;
  border-radius: var(--radius-xs);
  background-color: var(--color-danger-bg);
  color: var(--color-danger);
  font-size: 11px;
  font-weight: 700;
}

.product-card__wishlist {
  position: absolute;
  inset-block-start: 12px;
  inset-inline-end: 12px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  inline-size: 32px;
  block-size: 32px;
  border: none;
  border-radius: var(--radius-full);
  background-color: #ffffff;
  color: var(--color-ink-600);
  box-shadow: var(--shadow-sm);
  cursor: pointer;
  transition: color 0.15s ease, transform 0.15s ease;
}

.product-card__wishlist:hover {
  color: var(--color-primary);
  transform: scale(1.06);
}

.product-card__wishlist--active {
  color: var(--color-danger);
}

.product-card__body {
  flex: 1;
  padding: 16px;
  display: flex;
  flex-direction: column;
}

.product-card__meta {
  margin: 0 0 6px;
  font-size: 12px;
  line-height: 16px;
  color: var(--color-ink-400);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.product-card__title {
  margin: 0 0 4px;
  font-size: 14px;
  font-weight: 700;
  line-height: 20px;
  color: var(--color-ink-800);
}

.product-card__title-link:hover {
  color: var(--color-primary);
}

.product-card__desc {
  margin: 0 0 16px;
  font-size: 12px;
  line-height: 16px;
  color: var(--color-ink-500);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  flex: 1;
}

.product-card__footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-block-start: auto;
}

.product-card__price-group {
  display: flex;
  flex-direction: column;
}

.product-card__price {
  font-size: 16px;
  font-weight: 800;
  line-height: 20px;
  color: var(--color-ink-900);
}

.product-card__tax {
  font-size: 10px;
  font-weight: 500;
  color: var(--color-ink-400);
}

.product-card__cta {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 6px 12px;
  border-radius: var(--radius-md);
  background-color: var(--color-primary-tint);
  color: var(--color-primary);
  font-size: 12px;
  font-weight: 700;
  line-height: 16px;
  white-space: nowrap;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.product-card__cta:hover {
  background-color: var(--color-primary);
  color: #ffffff;
}

.product-card--compact .product-card__media {
  block-size: auto;
  aspect-ratio: 5 / 4;
  margin: 8px 8px 0;
  border-radius: var(--radius-md);
}

.product-card--compact .product-card__body {
  gap: 4px;
  padding: 10px 12px 12px;
}

.product-card--compact .product-card__cta {
  padding-inline: 8px;
}

@media (prefers-reduced-motion: reduce) {
  .product-card,
  .product-card__img,
  .product-card__wishlist {
    transition: none;
  }
}
</style>
