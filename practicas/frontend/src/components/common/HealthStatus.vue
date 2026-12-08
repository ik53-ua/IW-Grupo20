<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { Activity, Database, RefreshCw, Server } from 'lucide-vue-next'
import { fetchHealth, type HealthResponse } from '@/services/health'
import type { ApiError } from '@/types'

type HealthState = 'loading' | 'ok' | 'degraded' | 'offline'

const state = ref<HealthState>('loading')
const health = ref<HealthResponse | null>(null)
const errorMessage = ref('')
const lastChecked = ref<Date | null>(null)

const overallLabel = computed(() => {
  switch (state.value) {
    case 'ok':
      return 'Todo operativo'
    case 'degraded':
      return 'Servicio degradado'
    case 'offline':
      return 'Backend no disponible'
    default:
      return 'Comprobando…'
  }
})

const apiLabel = computed(() => {
  if (state.value === 'offline') return 'Sin conexión'
  if (state.value === 'loading') return 'Comprobando…'
  return 'Operativa'
})

const databaseLabel = computed(() => {
  if (state.value === 'ok') return 'Conectada'
  if (state.value === 'degraded') return 'Sin conexión'
  return 'Desconocida'
})

const formattedTime = computed(() => {
  if (!lastChecked.value) return '—'
  return new Intl.DateTimeFormat('es-ES', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  }).format(lastChecked.value)
})

async function checkHealth() {
  state.value = 'loading'
  errorMessage.value = ''

  try {
    health.value = await fetchHealth()
    state.value = health.value.status === 'ok' ? 'ok' : 'degraded'
  } catch (error) {
    const apiError = error as ApiError
    health.value = null
    // El backend responde 503 cuando la API vive pero PostgreSQL no.
    state.value = apiError.status === 503 ? 'degraded' : 'offline'
    errorMessage.value = apiError.message
  } finally {
    lastChecked.value = new Date()
  }
}

onMounted(checkHealth)
</script>

<template>
  <section class="health" aria-labelledby="health-title">
    <div class="health__head">
      <div>
        <h2 id="health-title" class="health__title">Estado del entorno</h2>
        <p class="health__meta">
          Backend FastAPI + PostgreSQL · última comprobación {{ formattedTime }}
        </p>
      </div>
      <button
        type="button"
        class="health__btn"
        :disabled="state === 'loading'"
        @click="checkHealth"
      >
        <RefreshCw :size="14" :class="{ 'is-spinning': state === 'loading' }" aria-hidden="true" />
        {{ state === 'loading' ? 'Comprobando…' : 'Comprobar de nuevo' }}
      </button>
    </div>

    <p class="health__overall" :class="`health__overall--${state}`">{{ overallLabel }}</p>

    <div class="health__grid">
      <article class="health__item">
        <Server :size="16" aria-hidden="true" />
        <div>
          <span class="health__label">Backend</span>
          <strong>{{ apiLabel }}</strong>
        </div>
      </article>

      <article class="health__item">
        <Database :size="16" aria-hidden="true" />
        <div>
          <span class="health__label">PostgreSQL</span>
          <strong>{{ databaseLabel }}</strong>
        </div>
      </article>

      <article class="health__item">
        <Activity :size="16" aria-hidden="true" />
        <div>
          <span class="health__label">Servicio</span>
          <strong>{{ health?.service ?? 'MODAHUB API' }}</strong>
        </div>
      </article>
    </div>

    <p v-if="errorMessage" class="health__error" role="alert">{{ errorMessage }}</p>
  </section>
</template>

<style scoped>
.health {
  padding: 20px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  background-color: var(--color-surface-card);
  box-shadow: var(--shadow-sm);
}

.health__head {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  justify-content: space-between;
}

.health__title {
  margin: 0;
  font-size: 16px;
  font-weight: 800;
  color: var(--color-ink-900);
}

.health__meta {
  margin: 4px 0 0;
  font-size: 12px;
  color: var(--color-ink-500);
}

.health__btn {
  display: inline-flex;
  gap: 6px;
  align-items: center;
  padding: 7px 12px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background-color: #ffffff;
  color: var(--color-ink-700);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.health__btn:hover:not(:disabled) {
  background-color: var(--color-surface-muted);
}

.health__btn:disabled {
  cursor: wait;
  opacity: 0.7;
}

.is-spinning {
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.health__overall {
  display: inline-block;
  margin: 16px 0;
  padding: 6px 12px;
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 700;
}

.health__overall--ok {
  background-color: var(--color-success-bg);
  color: var(--color-success);
}

.health__overall--degraded,
.health__overall--offline {
  background-color: var(--color-danger-bg);
  color: var(--color-danger);
}

.health__overall--loading {
  background-color: var(--color-surface-muted);
  color: var(--color-ink-500);
}

.health__grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 10px;
}

.health__item {
  display: flex;
  gap: 10px;
  align-items: center;
  padding: 12px 14px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  color: var(--color-primary);
  background-color: var(--color-surface-canvas);
}

.health__item div {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.health__label {
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--color-ink-400);
}

.health__item strong {
  font-size: 13px;
  color: var(--color-ink-800);
  overflow-wrap: anywhere;
}

.health__error {
  margin: 14px 0 0;
  font-size: 12px;
  color: var(--color-danger);
}
</style>
