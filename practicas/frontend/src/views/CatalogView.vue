<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter, type LocationQueryRaw } from 'vue-router'
import { ChevronLeft, ChevronRight, Search, X } from 'lucide-vue-next'
import CatalogSearch from '@/components/catalog/CatalogSearch.vue'
import CatalogSidebar from '@/components/catalog/CatalogSidebar.vue'
import ProductCard from '@/components/catalog/ProductCard.vue'
import ErrorBanner from '@/components/common/ErrorBanner.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import { fetchFeaturedProducts, fetchProducts, fetchQuickFilters } from '@/services/catalog'
import type {
  ApiError, CatalogFacet, CatalogFilters, CatalogProduct, CatalogSort,
  CategoriaFiltro, ProductsResponse, QuickFiltersResponse,
} from '@/types'

const route = useRoute()
const router = useRouter()
const facets: CatalogFacet[] = ['categoria', 'marca', 'talla', 'color', 'material']
const orders: { value: CatalogSort; label: string }[] = [
  { value: 'newest', label: 'Novedades' },
  { value: 'price_asc', label: 'Precio (menor a mayor)' },
  { value: 'price_desc', label: 'Precio (mayor a menor)' },
  { value: 'name_asc', label: 'Nombre (A–Z)' },
]
const genreNames: Record<string, string> = { HOMBRE: 'Hombre', MUJER: 'Mujer', NINOS: 'Niños', NINAS: 'Niñas' }
const euros = new Intl.NumberFormat('es-ES', { style: 'currency', currency: 'EUR' })

const options = ref<QuickFiltersResponse | null>(null)
const result = ref<ProductsResponse | null>(null)
const featured = ref<CatalogProduct[]>([])
const isLoading = ref(true)
const error = ref('')
const optionsError = ref('')
const reload = ref(0)
let requestedFeatured = false

function first(value: unknown): string {
  return typeof value === 'string' ? value : ''
}

function positiveInt(value: unknown): number | undefined {
  const raw = first(value)
  const number = Number(raw)
  return /^\d+$/.test(raw) && Number.isSafeInteger(number) && number > 0 ? number : undefined
}

const filters = computed<CatalogFilters>(() => {
  const values: CatalogFilters = {
    q: first(route.query.q).trim().slice(0, 120) || undefined,
    genero: first(route.params.genero).toUpperCase() || undefined,
    min_price: first(route.query.min_price) || undefined,
    max_price: first(route.query.max_price) || undefined,
    sort: orders.find(({ value }) => value === route.query.sort)?.value,
    page: positiveInt(route.query.page) ?? 1,
    limit: positiveInt(route.query.limit),
  }
  for (const facet of facets) {
    const raw = route.query[facet]
    const selected = (Array.isArray(raw) ? raw : [raw]).filter((item): item is string => Boolean(item))
    if (selected.length) values[facet] = [...new Set(selected)]
  }
  return values
})

const genreLabel = computed(() => filters.value.genero && genreNames[filters.value.genero])
const categories = computed(() => options.value?.categorias ?? [])
const categoryById = computed(() => new Map(categories.value.map((category) => [category.id, category])))

const categoryTrail = computed(() => {
  if (filters.value.categoria?.length !== 1) return []
  const trail: CategoriaFiltro[] = []
  let node = categories.value.find((category) => category.slug === filters.value.categoria?.[0])
  while (node && !trail.includes(node)) {
    trail.unshift(node)
    node = node.padre_id === null ? undefined : categoryById.value.get(node.padre_id)
  }
  return trail
})

const groups = computed(() => {
  const data = options.value
  if (!data) return []
  const children = new Map<number | null, CategoriaFiltro[]>()
  for (const category of data.categorias) {
    const siblings = children.get(category.padre_id) ?? []
    siblings.push(category)
    children.set(category.padre_id, siblings)
  }
  const counts = result.value?.facet_counts
  function tree(parent: number | null, depth = 0): { value: string; label: string; depth: number; count?: number }[] {
    return (children.get(parent) ?? []).flatMap((category) => {
      const descendants = tree(category.id, depth + 1)
      const count = counts
        ? (counts.categorias[category.id] ?? 0) + descendants.reduce(
          (sum, child) => child.depth === depth + 1 ? sum + (child.count ?? 0) : sum, 0,
        )
        : undefined
      return [{ value: category.slug, label: category.nombre, depth, count }, ...descendants]
    })
  }
  return [
    { key: 'categoria' as const, label: 'Categoría', options: tree(null) },
    { key: 'marca' as const, label: 'Marca', options: data.marcas.map((item) => ({
      value: item.slug, label: item.nombre, count: counts ? counts.marcas[item.id] ?? 0 : undefined,
    })) },
    { key: 'talla' as const, label: 'Talla', options: data.tallas.map((item) => ({ value: item.codigo, label: item.etiqueta })) },
    { key: 'color' as const, label: 'Color', options: data.colores.map((item) => ({ value: item.nombre, label: item.nombre, hex: item.codigo_hex })) },
    { key: 'material' as const, label: 'Material', options: data.materiales.map((item) => ({ value: item.nombre, label: item.nombre })) },
  ].filter((group) => group.options.length > 0)
})

function updateQuery(patch: LocationQueryRaw, genero = first(route.params.genero)) {
  const query = { ...route.query, page: undefined, ...patch }
  router.push(genero ? { name: 'catalog-genre', params: { genero }, query } : { name: 'catalog', query })
}

function toggleFacet(facet: CatalogFacet, value: string) {
  const current = filters.value[facet] ?? []
  const selected = current.includes(value) ? current.filter((entry) => entry !== value) : [...current, value]
  updateQuery({ [facet]: selected.length ? selected : undefined })
}

function clearFilters() {
  updateQuery({ categoria: undefined, marca: undefined, talla: undefined, color: undefined,
    material: undefined, min_price: undefined, max_price: undefined })
}

function applyPrice(min: string, max: string) {
  updateQuery({ min_price: min || undefined, max_price: max || undefined })
}

function changeOrder(event: Event) {
  const sort = (event.target as HTMLSelectElement).value
  updateQuery({ sort: sort === 'newest' ? undefined : sort })
}

const chips = computed(() => {
  const entries: { key: string; label: string; remove: () => void }[] = []
  if (genreLabel.value) entries.push({ key: 'genero', label: genreLabel.value, remove: () => updateQuery({}, '') })
  if (filters.value.q) entries.push({ key: 'q', label: `«${filters.value.q}»`, remove: () => updateQuery({ q: undefined }) })
  for (const facet of facets) {
    const group = groups.value.find(({ key }) => key === facet)
    for (const value of filters.value[facet] ?? []) {
      entries.push({
        key: `${facet}:${value}`,
        label: group?.options.find((option) => option.value === value)?.label ?? value,
        remove: () => toggleFacet(facet, value),
      })
    }
  }
  const { min_price: min, max_price: max } = filters.value
  if (min !== undefined || max !== undefined) {
    const label = min !== undefined && max !== undefined
      ? `${euros.format(Number(min))} – ${euros.format(Number(max))}`
      : min !== undefined ? `Desde ${euros.format(Number(min))}` : `Hasta ${euros.format(Number(max))}`
    entries.push({ key: 'precio', label, remove: () => applyPrice('', '') })
  }
  return entries
})

const pages = computed(() => {
  if (!result.value) return []
  const { page, total_pages: last } = result.value
  const numbers = [...new Set([1, page - 1, page, page + 1, last])]
    .filter((number) => number > 0 && number <= last).sort((a, b) => a - b)
  return numbers.flatMap((number, index): (number | string)[] =>
    index > 0 && number - numbers[index - 1]! > 1 ? [`gap-${number}`, number] : [number],
  )
})

const empty = computed(() => result.value?.total === 0)
const hasFacetFilters = computed(() => chips.value.some(({ key }) => key !== 'q' && key !== 'genero'))
const emptyChips = computed(() => chips.value.filter(({ key }) => key !== 'q'))
const shortcuts = computed(() => {
  const [product] = featured.value
  if (!product) return []
  const [term] = product.nombre.split(/\s+/)
  return [
    { label: term, to: { name: 'catalog', query: { q: term } } },
    { label: product.categoria.nombre, to: { name: 'catalog', query: { categoria: product.categoria.slug } } },
    { label: product.material.nombre, to: { name: 'catalog', query: { material: product.material.nombre } } },
    { label: product.marca.nombre, to: { name: 'catalog', query: { marca: product.marca.slug } } },
    { label: product.genero.nombre, to: { name: 'catalog-genre', params: { genero: product.genero.codigo.toLowerCase() } } },
  ]
})

async function loadOptions() {
  optionsError.value = ''
  try {
    options.value = await fetchQuickFilters()
  } catch {
    optionsError.value = 'No se pudieron cargar las opciones de filtrado.'
  }
}

async function loadRecommendations() {
  if (requestedFeatured) return
  requestedFeatured = true
  try {
    featured.value = (await fetchFeaturedProducts(4)).items
  } catch {
    requestedFeatured = false
  }
}

watch([filters, reload], async ([parameters], _, onCleanup) => {
  const controller = new AbortController()
  onCleanup(() => controller.abort())
  isLoading.value = true
  error.value = ''
  result.value = null
  try {
    const response = await fetchProducts({ ...parameters, facetas: true }, controller.signal)
    if (controller.signal.aborted) return
    if (response.page > Math.max(1, response.total_pages)) {
      await router.replace({ query: { ...route.query, page: response.total_pages > 1 ? response.total_pages : undefined } })
      return
    }
    result.value = response
    if (response.total === 0) void loadRecommendations()
  } catch (reason) {
    if (controller.signal.aborted) return
    const problem = reason as ApiError
    error.value = typeof problem.message === 'string'
      ? problem.message
      : 'Revisa los filtros y vuelve a intentarlo.'
  } finally {
    if (!controller.signal.aborted) isLoading.value = false
  }
}, { immediate: true })

onMounted(loadOptions)
</script>

<template>
  <div class="catalog">
    <div class="catalog__container">
      <nav class="catalog__breadcrumbs" aria-label="Migas de pan">
        <ol>
          <li><RouterLink :to="{ name: 'home' }">Inicio</RouterLink></li>
          <li v-if="genreLabel">
            <ChevronRight :size="13" aria-hidden="true" />
            <RouterLink v-if="categoryTrail.length || filters.q" :to="{ name: 'catalog-genre', params: { genero: route.params.genero } }">{{ genreLabel }}</RouterLink>
            <strong v-else aria-current="page">{{ genreLabel }}</strong>
          </li>
          <li v-for="(category, index) in categoryTrail" :key="category.id">
            <ChevronRight :size="13" aria-hidden="true" />
            <RouterLink
              v-if="index !== categoryTrail.length - 1 || filters.q"
              :to="filters.genero
                ? { name: 'catalog-genre', params: { genero: route.params.genero }, query: { ...route.query, categoria: category.slug, page: undefined } }
                : { name: 'catalog', query: { ...route.query, categoria: category.slug, page: undefined } }"
            >{{ category.nombre }}</RouterLink>
            <strong v-else aria-current="page">{{ category.nombre }}</strong>
          </li>
          <li v-if="filters.q">
            <ChevronRight :size="13" aria-hidden="true" />
            <strong aria-current="page">Búsqueda «{{ filters.q }}»</strong>
          </li>
          <li v-if="!genreLabel && !categoryTrail.length && !filters.q">
            <ChevronRight :size="13" aria-hidden="true" />
            <strong aria-current="page">Catálogo</strong>
          </li>
        </ol>
      </nav>

      <div class="catalog__toolbar" :class="{ 'catalog__toolbar--empty': empty }">
        <CatalogSearch :filters="filters" @search="(q) => updateQuery({ q: q || undefined })" />
        <label v-if="!empty" class="catalog__order">
          Ordenar
          <select :value="filters.sort ?? 'newest'" @change="changeOrder">
            <option v-for="order in orders" :key="order.value" :value="order.value">{{ order.label }}</option>
          </select>
        </label>
      </div>

      <div v-if="empty && emptyChips.length" class="catalog__summary">
        <button v-for="chip in emptyChips" :key="chip.key" type="button" class="catalog__chip" :aria-label="`Quitar ${chip.label}`" @click="chip.remove">
          {{ chip.label }} <X :size="12" aria-hidden="true" />
        </button>
      </div>
      <div v-if="empty" class="catalog__empty-panel" aria-live="polite">
        <span class="catalog__empty-icon"><Search :size="28" aria-hidden="true" /></span>
        <h1 v-if="filters.q">No hemos encontrado «{{ filters.q }}»</h1>
        <h1 v-else>No hay prendas con estos filtros</h1>
        <p v-if="result?.suggestion">
          ¿Quizás quisiste decir
          <button type="button" class="catalog__text-action" @click="updateQuery({ q: result.suggestion.q })">
            {{ result.suggestion.q }}
          </button>?
          ({{ result.suggestion.total }} {{ result.suggestion.total === 1 ? 'resultado' : 'resultados' }})
        </p>
        <div v-if="shortcuts.length" class="catalog__shortcuts">
          <span>Prueba con</span>
          <RouterLink v-for="shortcut in shortcuts" :key="shortcut.label" :to="shortcut.to" class="catalog__shortcut">{{ shortcut.label }}</RouterLink>
        </div>
        <p class="catalog__hint">La búsqueda ignora mayúsculas y tildes y sugiere correcciones para pequeñas erratas.</p>
        <div class="catalog__empty-actions">
          <button v-if="hasFacetFilters" type="button" class="catalog__text-action" @click="clearFilters">Quitar filtros</button>
          <RouterLink :to="{ name: 'catalog' }" class="catalog__text-action">Ver catálogo completo</RouterLink>
        </div>
      </div>

      <section v-if="empty && featured.length" class="catalog__recommendations" aria-labelledby="recommended-heading">
        <h2 id="recommended-heading">También te puede interesar</h2>
        <p>Productos destacados</p>
        <div class="catalog__grid">
          <ProductCard v-for="product in featured" :key="product.id" :product="product" compact />
        </div>
      </section>

      <div v-if="!empty" class="catalog__layout">
        <CatalogSidebar
          v-if="options"
          :groups="groups"
          :filters="filters"
          :max-price="Number(options.precio_maximo)"
          @toggle="toggleFacet"
          @price="applyPrice"
          @clear="clearFilters"
        />
        <ErrorBanner v-else-if="optionsError" :message="optionsError">
          <template #action><button type="button" class="catalog__text-action" @click="loadOptions">Reintentar</button></template>
        </ErrorBanner>

        <section class="catalog__results" aria-label="Resultados del catálogo" :aria-busy="isLoading">
          <div class="catalog__summary">
            <h1 v-if="result" aria-live="polite">{{ result.total }} {{ result.total === 1 ? 'producto' : 'productos' }}</h1>
            <button v-for="chip in chips" :key="chip.key" type="button" class="catalog__chip" :aria-label="`Quitar ${chip.label}`" @click="chip.remove">
              {{ chip.label }} <X :size="12" aria-hidden="true" />
            </button>
          </div>
          <LoadingSpinner v-if="isLoading" label="Cargando prendas…" />
          <ErrorBanner v-else-if="error" :message="error">
            <template #action><button type="button" class="catalog__text-action" @click="reload++">Reintentar</button></template>
          </ErrorBanner>
          <template v-else-if="result">
            <div class="catalog__grid">
              <ProductCard v-for="product in result.items" :key="product.id" :product="product" compact />
            </div>
            <div class="catalog__pagination">
              <nav v-if="result.total_pages > 1" aria-label="Paginación del catálogo">
                <button type="button" aria-label="Página anterior" :disabled="result.page === 1" @click="updateQuery({ page: result.page - 1 })"><ChevronLeft :size="16" aria-hidden="true" /></button>
                <template v-for="page in pages" :key="page">
                  <button
                    v-if="typeof page === 'number'"
                    type="button"
                    :aria-label="`Página ${page}`"
                    :aria-current="page === result.page ? 'page' : undefined"
                    @click="page !== result.page && updateQuery({ page })"
                  >{{ page }}</button>
                  <span v-else aria-hidden="true">…</span>
                </template>
                <button type="button" aria-label="Página siguiente" :disabled="result.page === result.total_pages" @click="updateQuery({ page: result.page + 1 })"><ChevronRight :size="16" aria-hidden="true" /></button>
              </nav>
              <span>Mostrando {{ (result.page - 1) * result.limit + 1 }}–{{ (result.page - 1) * result.limit + result.items.length }} de {{ result.total }}</span>
            </div>
          </template>
        </section>
      </div>
    </div>
  </div>
</template>

<style scoped>
.catalog {
  min-height: 65vh;
  background: var(--color-surface-canvas);
}

.catalog__container {
  max-width: var(--container-max-width);
  margin-inline: auto;
  padding: 28px 32px 48px;
}

.catalog__breadcrumbs ol,
.catalog__breadcrumbs li {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 5px;
}

.catalog__breadcrumbs ol {
  margin: 0 0 16px;
  padding: 0;
  list-style: none;
  font-size: 13px;
  overflow-wrap: anywhere;
}

.catalog__breadcrumbs a,
.catalog__breadcrumbs svg {
  color: var(--color-ink-500);
}

.catalog__toolbar {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 12px;
  margin-bottom: 20px;
}

.catalog__toolbar--empty {
  grid-template-columns: minmax(0, 1fr);
}

.catalog__order {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 10px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background: var(--color-surface-card);
  color: var(--color-ink-700);
  font-size: 13px;
}

.catalog__order select {
  min-height: 42px;
  border: 0;
  background: transparent;
  color: inherit;
  font: inherit;
}

.catalog__layout {
  display: grid;
  grid-template-columns: 232px minmax(0, 1fr);
  align-items: start;
  gap: 20px;
}

.catalog__results {
  grid-column: 2;
  min-width: 0;
}

.catalog__summary,
.catalog__pagination,
.catalog__pagination nav,
.catalog__shortcuts,
.catalog__empty-actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.catalog__summary {
  margin-bottom: 12px;
}

.catalog__summary h1 {
  margin: 0 4px 0 0;
  font-size: 15px;
}

.catalog__chip,
.catalog__shortcut {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 30px;
  padding: 3px 10px;
  border: 1px solid transparent;
  border-radius: var(--radius-full);
  background: var(--color-primary-soft);
  color: var(--color-primary-hover);
  font: inherit;
  font-size: 12px;
  cursor: pointer;
}

.catalog__chip:hover {
  border-color: var(--color-primary-light);
}

.catalog__grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.catalog__pagination {
  justify-content: center;
  margin-top: 20px;
  color: var(--color-ink-600);
  font-size: 12px;
}

.catalog__pagination button {
  display: grid;
  place-items: center;
  min-width: 36px;
  min-height: 36px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background: var(--color-surface-card);
  color: var(--color-ink-900);
  font: inherit;
  font-weight: 700;
  cursor: pointer;
}

.catalog__pagination button[aria-current='page'] {
  border-color: var(--color-primary);
  background: var(--color-primary);
  color: var(--color-surface-card);
}

.catalog__pagination button:disabled {
  color: var(--color-ink-400);
  cursor: default;
}

.catalog__empty-panel {
  padding: 30px 16px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  background: var(--color-surface-card);
  overflow-wrap: anywhere;
  text-align: center;
}

.catalog__empty-icon {
  display: inline-grid;
  place-items: center;
  width: 52px;
  height: 52px;
  border-radius: var(--radius-md);
  background: var(--color-primary-soft);
  color: var(--color-primary);
}

.catalog__empty-panel h1,
.catalog__recommendations h2 {
  margin: 10px 0 4px;
  font-size: 19px;
}

.catalog__empty-panel p,
.catalog__recommendations p {
  color: var(--color-ink-600);
  font-size: 13px;
}

.catalog__shortcuts,
.catalog__empty-actions {
  justify-content: center;
  font-size: 13px;
}

.catalog__shortcut {
  border-color: var(--color-border);
  background: var(--color-surface-card);
  color: var(--color-ink-800);
}

.catalog__shortcut:hover {
  background: var(--color-primary-tint);
}

.catalog__text-action {
  border: 0;
  background: transparent;
  color: var(--color-primary);
  font: inherit;
  font-weight: 700;
  cursor: pointer;
}

.catalog__text-action:hover {
  text-decoration: underline;
}

.catalog__recommendations {
  margin-top: 22px;
}

.catalog__recommendations p {
  margin: 0 0 16px;
}

@media (max-width: 1199px) {
  .catalog__grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 1023px) {
  .catalog__container {
    padding-inline: 24px;
  }

  .catalog__grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 767px) {
  .catalog__container {
    padding: 20px 16px 36px;
  }

  .catalog__layout,
  .catalog__toolbar {
    grid-template-columns: minmax(0, 1fr);
  }

  .catalog__results {
    grid-column: 1;
  }

  .catalog__pagination button,
  .catalog__chip,
  .catalog__shortcut {
    min-height: 40px;
  }
}

@media (max-width: 479px) {
  .catalog__grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
