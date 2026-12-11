<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { ArrowRight, Flame, RefreshCw, Search, X } from 'lucide-vue-next'
import ErrorBanner from '@/components/common/ErrorBanner.vue'
import HealthStatus from '@/components/common/HealthStatus.vue'
import ProductCard from '@/components/catalog/ProductCard.vue'
import { fetchFeaturedProducts, fetchQuickFilters } from '@/services/catalog'
import type { ApiError, FeaturedProduct, QuickFiltersResponse } from '@/types'

const router = useRouter()
const isDev = import.meta.env.DEV

const heroQuery = ref('')
const quickFilters = reactive({
  talla: '',
  color: '',
  marca: '',
  material: '',
})

const filterOptions = ref<QuickFiltersResponse>({
  generos: [],
  tallas: [],
  colores: [],
  marcas: [],
  materiales: [],
  categorias: [],
  precio_maximo: 0,
})

const featuredProducts = ref<FeaturedProduct[]>([])
const isLoadingFeatured = ref(true)
const featuredError = ref<string | null>(null)

const hasActiveQuickFilters = computed(() =>
  Boolean(
    quickFilters.talla ||
      quickFilters.color ||
      quickFilters.marca ||
      quickFilters.material,
  ),
)

function buildSearchQuery(): Record<string, string> {
  const query: Record<string, string> = {}
  const q = heroQuery.value.trim()
  if (q) query.q = q
  if (quickFilters.talla) query.talla = quickFilters.talla
  if (quickFilters.color) query.color = quickFilters.color
  if (quickFilters.marca) query.marca = quickFilters.marca
  if (quickFilters.material) query.material = quickFilters.material
  return query
}

function submitHeroSearch() {
  const query = buildSearchQuery()
  router.push(
    Object.keys(query).length > 0
      ? { name: 'catalog', query }
      : { name: 'catalog' },
  )
}

function resetQuickFilters() {
  quickFilters.talla = ''
  quickFilters.color = ''
  quickFilters.marca = ''
  quickFilters.material = ''
}

async function loadFeatured() {
  isLoadingFeatured.value = true
  featuredError.value = null
  try {
    const res = await fetchFeaturedProducts(12)
    featuredProducts.value = res.items
  } catch (err) {
    const apiErr = err as ApiError
    featuredError.value =
      apiErr?.message ||
      'No se pudieron cargar los productos destacados. Comprueba que el backend está en marcha.'
  } finally {
    isLoadingFeatured.value = false
  }
}

async function loadFilterOptions() {
  try {
    filterOptions.value = await fetchQuickFilters()
  } catch {
    // Los filtros rápidos degradan de forma silenciosa si el backend no responde todavía
  }
}

onMounted(() => {
  loadFeatured()
  loadFilterOptions()
})
</script>

<template>
  <section class="hero">
    <div class="hero__inner">
      <span class="hero__pill">Catálogo 100% Online</span>
      <h1 class="hero__title">Encuentra tu estilo con búsqueda inteligente</h1>
      <p class="hero__subtitle">
        Filtra miles de prendas por género, material, marca, talla o color en segundos.
      </p>

      <form class="search-panel" role="search" @submit.prevent="submitHeroSearch">
        <div class="search-panel__top">
          <Search :size="18" class="search-panel__icon" aria-hidden="true" />
          <input
            v-model="heroQuery"
            type="search"
            class="search-panel__input"
            placeholder="Buscar por prenda, referencia (DEMO-CHA-001), marca (Costa Norte), material (lino)..."
            aria-label="Buscador principal del catálogo"
          />
          <button type="submit" class="search-panel__btn">Buscar</button>
        </div>

        <div class="search-panel__filters">
          <div class="quick-filters">
            <span class="quick-filters__label">Filtros rápidos:</span>

            <select
              v-model="quickFilters.talla"
              class="quick-select"
              :class="{ 'quick-select--active': Boolean(quickFilters.talla) }"
              aria-label="Filtrar por talla"
            >
              <option value="">Talla</option>
              <option
                v-for="t in filterOptions.tallas"
                :key="t.id"
                :value="t.codigo"
              >
                {{ t.etiqueta }}
              </option>
            </select>

            <select
              v-model="quickFilters.color"
              class="quick-select"
              :class="{ 'quick-select--active': Boolean(quickFilters.color) }"
              aria-label="Filtrar por color"
            >
              <option value="">Color</option>
              <option
                v-for="c in filterOptions.colores"
                :key="c.id"
                :value="c.nombre"
              >
                {{ c.nombre }}
              </option>
            </select>

            <select
              v-model="quickFilters.marca"
              class="quick-select"
              :class="{ 'quick-select--active': Boolean(quickFilters.marca) }"
              aria-label="Filtrar por marca"
            >
              <option value="">Marca</option>
              <option
                v-for="m in filterOptions.marcas"
                :key="m.id"
                :value="m.slug"
              >
                {{ m.nombre }}
              </option>
            </select>

            <select
              v-model="quickFilters.material"
              class="quick-select"
              :class="{ 'quick-select--active': Boolean(quickFilters.material) }"
              aria-label="Filtrar por material"
            >
              <option value="">Material</option>
              <option
                v-for="mat in filterOptions.materiales"
                :key="mat.id"
                :value="mat.nombre"
              >
                {{ mat.nombre }}
              </option>
            </select>

            <button
              v-if="hasActiveQuickFilters"
              type="button"
              class="quick-filters__clear"
              @click="resetQuickFilters"
            >
              <X :size="12" aria-hidden="true" />
              <span>Limpiar</span>
            </button>
          </div>

          <RouterLink :to="{ name: 'catalog' }" class="search-panel__catalog-link">
            <span>Ver catálogo completo</span>
            <ArrowRight :size="14" aria-hidden="true" />
          </RouterLink>
        </div>
      </form>
    </div>
  </section>

  <section class="featured-section" aria-labelledby="featured-heading">
    <div class="featured-section__head">
      <div>
        <h2 id="featured-heading" class="featured-section__title">
          <Flame :size="20" class="featured-section__flame" aria-hidden="true" />
          <span>Productos Destacados</span>
        </h2>
        <p class="featured-section__sub">
          Escaparate principal visible justo al entrar a la tienda
        </p>
      </div>

      <RouterLink :to="{ name: 'catalog' }" class="featured-section__all">
        <span>Explorar todo el catálogo</span>
        <ArrowRight :size="14" aria-hidden="true" />
      </RouterLink>
    </div>

    <div v-if="isLoadingFeatured" class="products-grid" aria-busy="true" aria-label="Cargando productos destacados">
      <div v-for="n in 4" :key="n" class="product-skeleton" aria-hidden="true">
        <div class="product-skeleton__media" />
        <div class="product-skeleton__body">
          <div class="product-skeleton__line product-skeleton__line--sm" />
          <div class="product-skeleton__line product-skeleton__line--lg" />
          <div class="product-skeleton__line product-skeleton__line--md" />
          <div class="product-skeleton__row">
            <div class="product-skeleton__price" />
            <div class="product-skeleton__btn" />
          </div>
        </div>
      </div>
    </div>

    <ErrorBanner
      v-else-if="featuredError"
      :message="featuredError"
    >
      <template #action>
        <button type="button" class="retry-btn" @click="loadFeatured">
          <RefreshCw :size="14" aria-hidden="true" />
          <span>Reintentar</span>
        </button>
      </template>
    </ErrorBanner>

    <div v-else-if="featuredProducts.length === 0" class="empty-state">
      <p class="empty-state__title">Todavía no hay productos destacados publicados</p>
      <p class="empty-state__text">
        Explora el catálogo completo para descubrir todas las prendas disponibles.
      </p>
      <RouterLink :to="{ name: 'catalog' }" class="empty-state__cta">
        Ir al catálogo completo
      </RouterLink>
    </div>

    <div v-else class="products-grid">
      <ProductCard
        v-for="product in featuredProducts"
        :key="product.id"
        :product="product"
      />
    </div>

    <HealthStatus v-if="isDev" class="home-health" />
  </section>
</template>

<style scoped>
.hero {
  background: linear-gradient(180deg, rgba(238, 242, 255, 0.55) 0%, #ffffff 100%);
  border-block-end: 1px solid var(--color-surface-muted);
  padding: 52px 24px 56px;
}

.hero__inner {
  max-inline-size: 780px;
  margin-inline: auto;
  text-align: center;
}

.hero__pill {
  display: inline-block;
  padding: 4px 14px;
  border-radius: var(--radius-full);
  background-color: var(--color-primary-soft);
  color: var(--color-primary-hover);
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.hero__title {
  margin: 18px 0 10px;
  font-size: clamp(28px, 4vw, 36px);
  font-weight: 800;
  line-height: 1.25;
  letter-spacing: -0.02em;
  color: var(--color-ink-900);
}

.hero__subtitle {
  margin: 0 auto 28px;
  max-inline-size: 560px;
  font-size: 14px;
  line-height: 20px;
  color: var(--color-ink-500);
}

.search-panel {
  background-color: var(--color-surface-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.08), 0 8px 10px -6px rgba(0, 0, 0, 0.06);
  padding: 10px;
  text-align: start;
}

.search-panel:focus-within {
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.14), 0 20px 25px -5px rgba(0, 0, 0, 0.08);
}

.search-panel__top {
  display: flex;
  align-items: center;
  gap: 10px;
  padding-inline: 10px 0;
}

.search-panel__icon {
  color: var(--color-ink-400);
  flex-shrink: 0;
}

.search-panel__input {
  flex: 1;
  min-inline-size: 0;
  block-size: 40px;
  border: none;
  outline: none;
  font-size: 14px;
  color: var(--color-ink-900);
  background: transparent;
}

.search-panel__input::placeholder {
  color: var(--color-ink-400);
}

.search-panel__btn {
  block-size: 40px;
  padding-inline: 22px;
  border: none;
  border-radius: var(--radius-lg);
  background-color: var(--color-primary);
  color: #ffffff;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: var(--shadow-md);
  transition: background-color 0.15s ease;
  flex-shrink: 0;
}

.search-panel__btn:hover {
  background-color: var(--color-primary-hover);
}

.search-panel__filters {
  margin-block-start: 10px;
  padding: 10px 6px 2px;
  border-block-start: 1px solid var(--color-surface-muted);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.quick-filters {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.quick-filters__label {
  font-size: 12px;
  font-weight: 500;
  color: var(--color-ink-400);
}

.quick-select {
  block-size: 28px;
  padding-inline: 10px 22px;
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  background-color: var(--color-surface-muted);
  color: var(--color-ink-700);
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
}

.quick-select:hover {
  background-color: var(--color-border);
}

.quick-select--active {
  background-color: var(--color-primary-tint);
  border-color: var(--color-primary-soft);
  color: var(--color-primary-hover);
  font-weight: 600;
}

.quick-filters__clear {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  block-size: 26px;
  padding-inline: 8px;
  border: none;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--color-ink-500);
  font-size: 11px;
  font-weight: 600;
  cursor: pointer;
}

.quick-filters__clear:hover {
  background-color: var(--color-surface-muted);
  color: var(--color-ink-900);
}

.search-panel__catalog-link {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  font-weight: 600;
  color: var(--color-primary);
  white-space: nowrap;
}

.search-panel__catalog-link:hover {
  color: var(--color-primary-hover);
}

.featured-section {
  max-inline-size: var(--container-max-width);
  margin-inline: auto;
  padding: 40px 24px 56px;
}

.featured-section__head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  margin-block-end: 24px;
}

.featured-section__title {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 4px;
  font-size: 20px;
  font-weight: 700;
  line-height: 28px;
  color: var(--color-ink-900);
}

.featured-section__flame {
  color: var(--color-warning-accent);
  flex-shrink: 0;
}

.featured-section__sub {
  margin: 0;
  font-size: 12px;
  color: var(--color-ink-500);
}

.featured-section__all {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  font-weight: 600;
  color: var(--color-primary);
}

.featured-section__all:hover {
  color: var(--color-primary-hover);
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 20px;
}

.product-skeleton {
  background-color: var(--color-surface-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.product-skeleton__media {
  block-size: 240px;
  background-color: var(--color-surface-muted);
  animation: pulse 1.4s ease-in-out infinite;
}

.product-skeleton__body {
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.product-skeleton__line {
  block-size: 12px;
  border-radius: var(--radius-xs);
  background-color: var(--color-surface-muted);
  animation: pulse 1.4s ease-in-out infinite;
}

.product-skeleton__line--sm {
  inline-size: 48%;
}

.product-skeleton__line--lg {
  block-size: 16px;
  inline-size: 78%;
}

.product-skeleton__line--md {
  inline-size: 92%;
}

.product-skeleton__row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-block-start: 8px;
}

.product-skeleton__price {
  inline-size: 64px;
  block-size: 20px;
  border-radius: var(--radius-xs);
  background-color: var(--color-surface-muted);
}

.product-skeleton__btn {
  inline-size: 88px;
  block-size: 28px;
  border-radius: var(--radius-md);
  background-color: var(--color-surface-muted);
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.45;
  }
}

.retry-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border: 1px solid currentColor;
  border-radius: var(--radius-sm);
  background-color: #ffffff;
  color: var(--color-danger);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.retry-btn:hover {
  background-color: var(--color-danger-bg);
}

.empty-state {
  padding: 40px 24px;
  text-align: center;
  background-color: var(--color-surface-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
}

.empty-state__title {
  margin: 0 0 6px;
  font-size: 16px;
  font-weight: 700;
  color: var(--color-ink-900);
}

.empty-state__text {
  margin: 0 0 18px;
  font-size: 13px;
  color: var(--color-ink-500);
}

.empty-state__cta {
  display: inline-flex;
  align-items: center;
  padding: 9px 18px;
  border-radius: var(--radius-md);
  background-color: var(--color-primary);
  color: #ffffff;
  font-size: 13px;
  font-weight: 600;
}

.home-health {
  margin-block-start: 36px;
}

@media (max-width: 640px) {
  .hero {
    padding: 36px 16px 40px;
  }

  .search-panel__top {
    flex-wrap: wrap;
    padding-inline: 6px;
  }

  .search-panel__btn {
    inline-size: 100%;
  }

  .featured-section {
    padding: 28px 16px 44px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .product-skeleton__media,
  .product-skeleton__line {
    animation: none;
  }
}
</style>
