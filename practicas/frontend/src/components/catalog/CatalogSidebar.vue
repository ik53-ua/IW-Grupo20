<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { SlidersHorizontal } from 'lucide-vue-next'
import type { CatalogFacet, CatalogFilters } from '@/types/catalog'

interface FilterOption {
  value: string
  label: string
  hex?: string
  depth?: number
  count?: number
}

const props = defineProps<{
  groups: { key: CatalogFacet; label: string; options: FilterOption[] }[]
  filters: CatalogFilters
  maxPrice: number
}>()
const emit = defineEmits<{
  toggle: [facet: CatalogFacet, value: string]
  price: [min: string, max: string]
  clear: []
}>()

const expanded = ref(false)
const minimum = ref('')
const maximum = ref('')
const primaryFacets: CatalogFacet[] = ['categoria', 'marca']
const sections = computed(() => [
  ...props.groups.filter(({ key }) => primaryFacets.includes(key)),
  { key: 'precio' as const },
  ...props.groups.filter(({ key }) => !primaryFacets.includes(key)),
])
const invalidPrice = computed(() =>
  minimum.value !== '' && maximum.value !== '' && Number(minimum.value) > Number(maximum.value),
)

watch(() => [props.filters.min_price, props.filters.max_price], ([min, max]) => {
  minimum.value = min ?? ''
  maximum.value = max ?? ''
}, { immediate: true })

const rangeMax = computed(() => Math.ceil(Math.max(
  props.maxPrice,
  Number(props.filters.max_price) || 0,
  Number(props.filters.min_price) || 0,
  1,
)))
const lowerPercent = computed(() => Math.max(0, Math.min(100, Number(minimum.value) / rangeMax.value * 100)))
const upperPercent = computed(() => maximum.value ? Math.min(100, Number(maximum.value) / rangeMax.value * 100) : 100)

function adjustRange(event: Event, edge: 'min' | 'max') {
  const value = Number((event.target as HTMLInputElement).value)
  if (edge === 'min') minimum.value = String(Math.min(value, maximum.value ? Number(maximum.value) : rangeMax.value))
  else maximum.value = String(Math.max(value, Number(minimum.value)))
}
</script>

<template>
  <aside class="catalog-sidebar" aria-label="Filtros del catálogo">
    <header class="catalog-sidebar__header">
      <h2><SlidersHorizontal :size="17" aria-hidden="true" /> Afinar búsqueda</h2>
      <button class="catalog-sidebar__expand" type="button" aria-controls="catalog-filters" :aria-expanded="expanded" @click="expanded = !expanded">
        {{ expanded ? 'Ocultar filtros' : 'Mostrar filtros' }}
      </button>
      <button class="catalog-sidebar__clear" type="button" @click="emit('clear')">Limpiar</button>
    </header>

    <div id="catalog-filters" class="catalog-sidebar__body" :class="{ 'catalog-sidebar__body--expanded': expanded }">
      <template v-for="group in sections" :key="group.key">
        <form v-if="group.key === 'precio'" @submit.prevent="!invalidPrice && emit('price', minimum, maximum)">
          <fieldset>
            <legend>Precio</legend>
            <div
              v-if="maxPrice > 0"
              class="catalog-sidebar__range"
              :style="{ '--range-from': `${lowerPercent}%`, '--range-to': `${upperPercent}%` }"
            >
              <input type="range" min="0" :max="rangeMax" :value="minimum || 0" aria-label="Ajustar precio mínimo" @input="adjustRange($event, 'min')" />
              <input type="range" min="0" :max="rangeMax" :value="maximum || rangeMax" aria-label="Ajustar precio máximo" @input="adjustRange($event, 'max')" />
            </div>
            <div class="catalog-sidebar__price-inputs">
              <label>Mín. (€)<input v-model="minimum" type="number" min="0" step="0.01" placeholder="0" /></label>
              <label>Máx. (€)<input v-model="maximum" type="number" min="0" step="0.01" :placeholder="String(maxPrice || 'Sin límite')" /></label>
            </div>
            <p v-if="invalidPrice" class="catalog-sidebar__price-error" role="alert">El mínimo debe ser menor o igual al máximo.</p>
            <button type="submit" :disabled="invalidPrice">Aplicar precio</button>
          </fieldset>
        </form>

        <fieldset v-else>
          <legend>{{ group.label }}</legend>
          <label
            v-for="(option, index) in group.options"
            :key="option.value"
            class="catalog-sidebar__option"
            :style="{ paddingInlineStart: `${(option.depth ?? 0) * 12}px` }"
          >
            <input
              type="checkbox"
              :aria-label="option.label"
              :aria-describedby="option.count === undefined ? undefined : `count-${group.key}-${index}`"
              :checked="filters[group.key]?.includes(option.value)"
              @change="emit('toggle', group.key, option.value)"
            />
            <span v-if="option.hex" class="catalog-sidebar__swatch" :style="{ backgroundColor: option.hex }" aria-hidden="true" />
            {{ option.label }}
            <span v-if="option.count !== undefined" :id="`count-${group.key}-${index}`" class="catalog-sidebar__count">({{ option.count }})</span>
          </label>
        </fieldset>
      </template>
    </div>
  </aside>
</template>

<style scoped>
.catalog-sidebar {
  min-width: 0;
  padding: 18px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  background: var(--color-surface-card);
}

.catalog-sidebar__header,
.catalog-sidebar h2 {
  display: flex;
  align-items: center;
  gap: 8px;
}

.catalog-sidebar__header {
  justify-content: space-between;
  flex-wrap: wrap;
}

.catalog-sidebar h2 {
  margin: 0;
  font-size: 14px;
}

.catalog-sidebar h2 svg,
.catalog-sidebar button {
  color: var(--color-primary);
}

.catalog-sidebar button {
  min-height: 36px;
  padding: 3px 4px;
  border: 0;
  background: transparent;
  font: inherit;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

.catalog-sidebar button:hover {
  text-decoration: underline;
}

.catalog-sidebar button:disabled {
  color: var(--color-ink-500);
  cursor: default;
}

.catalog-sidebar .catalog-sidebar__expand {
  display: none;
}

.catalog-sidebar__body {
  display: grid;
  gap: 18px;
  margin-top: 12px;
}

.catalog-sidebar fieldset {
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

.catalog-sidebar legend {
  margin-bottom: 5px;
  font-size: 13px;
  font-weight: 800;
}

.catalog-sidebar__option {
  display: flex;
  align-items: center;
  min-height: 28px;
  gap: 7px;
  font-size: 13px;
  color: var(--color-ink-700);
  cursor: pointer;
}

.catalog-sidebar__option input {
  width: 15px;
  height: 15px;
  margin: 0;
  flex-shrink: 0;
  accent-color: var(--color-primary);
}

.catalog-sidebar__swatch {
  width: 12px;
  height: 12px;
  flex-shrink: 0;
  border: 1px solid var(--color-border);
  border-radius: 50%;
}

.catalog-sidebar__count {
  color: var(--color-ink-500);
  font-size: 11px;
}

.catalog-sidebar__range {
  position: relative;
  display: grid;
  align-items: center;
  min-height: 30px;
}

.catalog-sidebar__range::before {
  content: '';
  position: absolute;
  inset-inline: 8px;
  height: 4px;
  border-radius: var(--radius-full);
  background: linear-gradient(to right, var(--color-border) var(--range-from), var(--color-primary) var(--range-from) var(--range-to), var(--color-border) var(--range-to));
}

.catalog-sidebar__range input {
  grid-area: 1 / 1;
  position: relative;
  width: 100%;
  margin: 0;
  pointer-events: none;
  appearance: none;
  background: transparent;
}

.catalog-sidebar__range input::-webkit-slider-thumb {
  width: 15px;
  height: 15px;
  appearance: none;
  border: 2px solid var(--color-primary);
  border-radius: 50%;
  background: var(--color-surface-card);
  pointer-events: auto;
  cursor: ew-resize;
}

.catalog-sidebar__range input::-moz-range-thumb {
  width: 12px;
  height: 12px;
  border: 2px solid var(--color-primary);
  border-radius: 50%;
  background: var(--color-surface-card);
  pointer-events: auto;
  cursor: ew-resize;
}

.catalog-sidebar__price-inputs {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}

.catalog-sidebar__price-inputs label {
  font-size: 12px;
}

.catalog-sidebar__price-inputs input {
  width: 100%;
  min-width: 0;
  margin-block: 4px;
  padding: 8px 5px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  font: inherit;
}

.catalog-sidebar__price-error {
  color: var(--color-danger);
  font-size: 12px;
}

@media (max-width: 767px) {
  .catalog-sidebar .catalog-sidebar__expand {
    display: inline-block;
  }

  .catalog-sidebar__body:not(.catalog-sidebar__body--expanded) {
    display: none;
  }

  .catalog-sidebar__option,
  .catalog-sidebar button {
    min-height: 40px;
  }
}
</style>
