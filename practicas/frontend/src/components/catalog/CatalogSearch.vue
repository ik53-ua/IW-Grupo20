<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { Search } from 'lucide-vue-next'
import { useRouter } from 'vue-router'
import { fetchProducts } from '@/services/catalog'
import type { CatalogFilters, CatalogProduct } from '@/types/catalog'

const props = defineProps<{ filters: CatalogFilters }>()
const emit = defineEmits<{ search: [value: string] }>()
const router = useRouter()
const query = ref('')
const open = ref(false)
const activeIndex = ref(-1)
const suggestions = ref<CatalogProduct[]>([])
const visible = computed(() => open.value && suggestions.value.length > 0)
const euros = new Intl.NumberFormat('es-ES', { style: 'currency', currency: 'EUR' })

watch(() => props.filters.q, (value) => {
  query.value = value ?? ''
  open.value = false
}, { immediate: true })

watch([query, open, () => props.filters], ([value, isOpen, filters], _, onCleanup) => {
  suggestions.value = []
  activeIndex.value = -1
  const q = value.trim()
  if (!isOpen || q.length < 2) return

  const controller = new AbortController()
  const timer = window.setTimeout(async () => {
    try {
      const { items } = await fetchProducts(
        { ...filters, q, page: 1, limit: 5, sugerir: false },
        controller.signal,
      )
      if (!controller.signal.aborted) suggestions.value = items
    } catch {
      // La búsqueda enviada con el formulario muestra sus propios errores.
    }
  }, 250)
  onCleanup(() => {
    window.clearTimeout(timer)
    controller.abort()
  })
})

function moveSelection(direction: number) {
  if (!visible.value) return
  const length = suggestions.value.length
  if (activeIndex.value === -1) {
    activeIndex.value = direction > 0 ? 0 : length - 1
    return
  }
  activeIndex.value = (activeIndex.value + direction + length) % length
}

function openProduct(product: CatalogProduct) {
  open.value = false
  router.push({ name: 'product-detail', params: { id: product.id } })
}

function submit() {
  const selected = suggestions.value[activeIndex.value]
  if (visible.value && selected) {
    openProduct(selected)
    return
  }
  open.value = false
  emit('search', query.value.trim())
}
</script>

<template>
  <form class="catalog-search" role="search" @submit.prevent="submit">
    <div class="catalog-search__field">
      <input
        v-model="query"
        type="search"
        role="combobox"
        aria-label="Buscar prendas"
        aria-autocomplete="list"
        :aria-expanded="visible"
        :aria-controls="visible ? 'catalog-search-options' : undefined"
        :aria-activedescendant="visible && activeIndex >= 0 ? `catalog-option-${activeIndex}` : undefined"
        autocomplete="off"
        maxlength="120"
        placeholder="Buscar por prenda, referencia, marca o material…"
        @focus="open = true"
        @input="open = true"
        @blur="open = false"
        @keydown.down.prevent="moveSelection(1)"
        @keydown.up.prevent="moveSelection(-1)"
        @keydown.esc.prevent="open = false"
      />
      <button type="submit" aria-label="Buscar" @pointerdown.prevent>
        <Search :size="19" aria-hidden="true" />
      </button>
    </div>
    <ul v-if="visible" id="catalog-search-options" class="catalog-search__options" role="listbox" aria-label="Sugerencias de prendas">
      <li
        v-for="(product, index) in suggestions"
        :id="`catalog-option-${index}`"
        :key="product.id"
        role="option"
        :aria-selected="index === activeIndex"
        @pointerdown.prevent
        @click="openProduct(product)"
      >
        <img v-if="product.foto_principal" :src="product.foto_principal" alt="" />
        <span>
          <strong>{{ product.nombre }}</strong>
          <small>{{ product.marca.nombre }} · {{ product.genero.nombre }} · {{ euros.format(Number(product.precio)) }}</small>
        </span>
      </li>
    </ul>
  </form>
</template>

<style scoped>
.catalog-search {
  position: relative;
  min-width: 0;
}

.catalog-search__field {
  display: flex;
  align-items: center;
  min-height: 44px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background: var(--color-surface-card);
}

.catalog-search__field:focus-within {
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px var(--color-primary-soft);
}

.catalog-search input {
  flex: 1;
  min-width: 0;
  padding: 10px 12px;
  border: 0;
  outline: 0;
  background: transparent;
  color: var(--color-ink-900);
  font: inherit;
}

.catalog-search button {
  display: grid;
  place-items: center;
  width: 44px;
  min-height: 42px;
  border: 0;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--color-primary);
  cursor: pointer;
}

.catalog-search__options {
  position: absolute;
  z-index: 5;
  inset: calc(100% + 4px) 0 auto;
  margin: 0;
  padding: 6px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background: var(--color-surface-card);
  box-shadow: var(--shadow-md);
  list-style: none;
}

.catalog-search__options li {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 44px;
  padding: 6px 8px;
  border-radius: var(--radius-sm);
  cursor: pointer;
}

.catalog-search__options li:hover,
.catalog-search__options li[aria-selected='true'] {
  background: var(--color-primary-soft);
}

.catalog-search__options img {
  width: 32px;
  height: 32px;
  object-fit: cover;
  border-radius: var(--radius-sm);
}

.catalog-search__options small {
  display: block;
  color: var(--color-ink-600);
}
</style>
