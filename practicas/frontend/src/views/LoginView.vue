<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { Lock, Mail } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import type { ApiError } from '@/types'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const email = ref('')
const password = ref('')
const loading = ref(false)
const errorMessage = ref('')

async function handleLogin() {
  errorMessage.value = ''
  loading.value = true

  try {
    await authStore.login(email.value.trim(), password.value)
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/'
    await router.push(redirect)
  } catch (error) {
    errorMessage.value = (error as ApiError).message || 'No se pudo iniciar sesión.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section class="auth-page">
    <div class="auth-card">
      <h1 class="auth-card__title">Iniciar Sesión</h1>
      <p class="auth-card__subtitle">
        Accede a tu cuenta MODAHUB para gestionar tu carrito, lista de deseos y pedidos.
      </p>

      <form class="auth-form" @submit.prevent="handleLogin">
        <label class="auth-field">
          <span class="auth-field__label">Correo electrónico</span>
          <div class="auth-field__box">
            <Mail :size="15" aria-hidden="true" />
            <input
              v-model="email"
              type="email"
              placeholder="cliente@modahub.es"
              autocomplete="email"
              required
            />
          </div>
        </label>

        <label class="auth-field">
          <span class="auth-field__label">Contraseña</span>
          <div class="auth-field__box">
            <Lock :size="15" aria-hidden="true" />
            <input
              v-model="password"
              type="password"
              placeholder="••••••••"
              autocomplete="current-password"
              required
            />
          </div>
        </label>

        <p v-if="errorMessage" class="auth-error" role="alert">{{ errorMessage }}</p>

        <button type="submit" class="auth-submit" :disabled="loading">
          {{ loading ? 'Entrando…' : 'Entrar' }}
        </button>
      </form>

      <p class="auth-card__footer">
        ¿No tienes cuenta?
        <RouterLink :to="{ name: 'register' }" class="auth-card__link">Regístrate aquí</RouterLink>
      </p>
    </div>
  </section>
</template>

<style scoped>
.auth-page {
  max-inline-size: var(--container-max-width);
  margin-inline: auto;
  padding: 56px 24px;
  display: grid;
  place-items: center;
}

.auth-card {
  inline-size: 100%;
  max-inline-size: 420px;
  padding: 32px 28px;
  background-color: var(--color-surface-card);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-md);
}

.auth-card__title {
  margin: 0 0 6px;
  font-size: 22px;
  font-weight: 800;
  color: var(--color-ink-900);
}

.auth-card__subtitle {
  margin: 0 0 22px;
  font-size: 13px;
  color: var(--color-ink-500);
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.auth-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.auth-field__label {
  font-size: 12px;
  font-weight: 600;
  color: var(--color-ink-700);
}

.auth-field__box {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-inline: 12px;
  block-size: 40px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  color: var(--color-ink-400);
  background-color: var(--color-surface-card);
}

.auth-field__box input {
  flex: 1;
  border: none;
  outline: none;
  font-size: 13px;
  color: var(--color-ink-900);
  background: transparent;
}

.auth-submit {
  margin-block-start: 6px;
  block-size: 40px;
  border: none;
  border-radius: var(--radius-md);
  background-color: var(--color-primary);
  color: #ffffff;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}

.auth-submit:hover:not(:disabled) {
  background-color: var(--color-primary-hover);
}

.auth-submit:disabled {
  cursor: wait;
  opacity: 0.7;
}

.auth-error {
  margin: 0;
  padding: 10px 12px;
  border: 1px solid #fecaca;
  border-radius: var(--radius-md);
  font-size: 12px;
  font-weight: 600;
  color: var(--color-danger);
  background-color: var(--color-danger-bg);
}

.auth-card__footer {
  margin: 20px 0 0;
  text-align: center;
  font-size: 13px;
  color: var(--color-ink-500);
}

.auth-card__link {
  font-weight: 700;
  color: var(--color-primary);
}
</style>
