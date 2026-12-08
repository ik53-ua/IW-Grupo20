<script setup>
import { computed, onMounted, ref } from 'vue'
import { API_BASE_URL, fetchHealth } from './services/api'

const loading = ref(false)
const health = ref(null)
const httpStatus = ref(null)
const error = ref('')
const lastChecked = ref(null)

const apiState = computed(() => {
  if (error.value) return { label: 'Sin conexión', tone: 'danger' }
  if (!health.value) return { label: 'Sin datos', tone: 'muted' }
  return { label: 'Operativa', tone: 'success' }
})

const databaseState = computed(() => {
  if (error.value || !health.value) return { label: 'Desconocido', tone: 'muted' }
  return health.value.database === 'ok'
    ? { label: 'Conectada', tone: 'success' }
    : { label: 'Sin conexión', tone: 'danger' }
})

const overallTone = computed(() => {
  if (loading.value) return 'muted'
  if (error.value || health.value?.status === 'degraded') return 'danger'
  if (!health.value) return 'muted'
  return 'success'
})

const overallLabel = computed(() => {
  if (loading.value) return 'Comprobando…'
  if (error.value) return 'Backend no disponible'
  if (health.value?.status === 'degraded') return 'Servicio degradado'
  if (health.value?.status === 'ok') return 'Todo operativo'
  return 'Pendiente de comprobar'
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
  loading.value = true
  error.value = ''

  const controller = new AbortController()
  const timeout = setTimeout(() => controller.abort(), 8000)

  try {
    const result = await fetchHealth(controller.signal)
    health.value = result.data
    httpStatus.value = result.status

    if (!result.ok && !result.data) {
      error.value = `El backend respondió con HTTP ${result.status}.`
    }
  } catch (err) {
    health.value = null
    httpStatus.value = null
    error.value =
      err.name === 'AbortError'
        ? 'La petición ha superado el tiempo de espera (8 s).'
        : `No se pudo contactar con el backend en ${API_BASE_URL}.`
  } finally {
    clearTimeout(timeout)
    lastChecked.value = new Date()
    loading.value = false
  }
}

onMounted(checkHealth)
</script>

<template>
  <div class="page">
    <header class="hero">
      <p class="eyebrow">MODAHUB · Ingeniería Web · Grupo 20</p>
      <h1>Hola mundo <span>Vue + FastAPI + PostgreSQL</span></h1>
      <p class="lede">
        Entorno local reproducible: este frontend consulta el endpoint de salud del
        backend y muestra en vivo el estado de su conexión con la base de datos.
      </p>
    </header>

    <section class="card" aria-labelledby="estado-sistema">
      <div class="card-head">
        <div>
          <h2 id="estado-sistema">Estado del sistema</h2>
          <p class="meta">Última comprobación: {{ formattedTime }}</p>
        </div>
        <button class="button" type="button" :disabled="loading" @click="checkHealth">
          <span v-if="loading" class="spinner" aria-hidden="true"></span>
          {{ loading ? 'Comprobando…' : 'Comprobar de nuevo' }}
        </button>
      </div>

      <p class="overall" :class="`is-${overallTone}`">
        <span class="dot" aria-hidden="true"></span>
        {{ overallLabel }}
      </p>

      <div class="grid">
        <article class="stat">
          <p class="stat-label">Backend</p>
          <p class="stat-value" :class="`is-${apiState.tone}`">{{ apiState.label }}</p>
          <p class="stat-detail">
            {{ httpStatus ? `HTTP ${httpStatus}` : 'FastAPI · /api/health' }}
          </p>
        </article>

        <article class="stat">
          <p class="stat-label">PostgreSQL</p>
          <p class="stat-value" :class="`is-${databaseState.tone}`">
            {{ databaseState.label }}
          </p>
          <p class="stat-detail">
            {{ health?.database === 'ok' ? 'SELECT 1 correcto' : 'Revisa el contenedor y el .env' }}
          </p>
        </article>

        <article class="stat">
          <p class="stat-label">Servicio</p>
          <p class="stat-value">{{ health?.service ?? 'MODAHUB API' }}</p>
          <p class="stat-detail">
            v{{ health?.version ?? '0.1.0' }} · {{ health?.environment ?? 'development' }}
          </p>
        </article>
      </div>

      <p v-if="error" class="alert" role="alert">{{ error }}</p>

      <details v-if="health" class="raw">
        <summary>Respuesta del endpoint</summary>
        <pre>{{ JSON.stringify(health, null, 2) }}</pre>
      </details>
    </section>

    <footer class="footer">
      <span>API: <code>{{ API_BASE_URL }}</code></span>
      <span>
        Swagger:
        <a :href="`${API_BASE_URL}/docs`" target="_blank" rel="noreferrer">/docs</a>
      </span>
    </footer>
  </div>
</template>
