<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { Lock, Mail, Shirt } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import type { ApiError } from '@/types'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const email = ref('')
const password = ref('')
const loading = ref(false)
const errorMessage = ref('')

async function handleAdminLogin() {
  errorMessage.value = ''
  loading.value = true

  try {
    const user = await authStore.login(email.value.trim(), password.value)

    if (user.rol !== 'ADMIN') {
      await authStore.logout()
      errorMessage.value = 'Esta cuenta no tiene permisos de administrador.'
      return
    }

    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/admin'
    await router.push(redirect)
  } catch (error) {
    errorMessage.value = (error as ApiError).message || 'No se pudo iniciar sesión.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="admin-login">
    <div class="admin-login__card">
      <div class="admin-login__brand">
        <Shirt :size="24" class="admin-login__icon" aria-hidden="true" />
        <span>MODA</span><span class="admin-login__accent">ADMIN</span>
      </div>

      <h1 class="admin-login__title">Acceso al Backoffice</h1>
      <p class="admin-login__subtitle">
        Área restringida para administradores de la tienda MODAHUB.
      </p>

      <form class="admin-login__form" @submit.prevent="handleAdminLogin">
        <label class="admin-login__field">
          <span>Email de administrador</span>
          <div class="admin-login__input">
            <Mail :size="15" aria-hidden="true" />
            <input
              v-model="email"
              type="email"
              placeholder="admin@modahub.es"
              autocomplete="email"
              required
            />
          </div>
        </label>

        <label class="admin-login__field">
          <span>Contraseña</span>
          <div class="admin-login__input">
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

        <p v-if="errorMessage" class="admin-login__error" role="alert">{{ errorMessage }}</p>

        <button type="submit" class="admin-login__submit" :disabled="loading">
          {{ loading ? 'Entrando…' : 'Iniciar sesión' }}
        </button>
      </form>

      <RouterLink to="/" class="admin-login__back">← Volver a la tienda pública</RouterLink>
    </div>
  </main>
</template>

<style scoped>
.admin-login {
  min-block-size: 100vh;
  display: grid;
  place-items: center;
  padding: 24px;
  background-color: var(--color-ink-900);
}

.admin-login__card {
  inline-size: 100%;
  max-inline-size: 400px;
  padding: 32px 28px;
  background-color: var(--color-surface-card);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
}

.admin-login__brand {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-block-end: 16px;
  font-size: 20px;
  font-weight: 800;
  color: var(--color-ink-900);
}

.admin-login__icon,
.admin-login__accent {
  color: var(--color-primary);
}

.admin-login__title {
  margin: 0 0 6px;
  font-size: 20px;
  font-weight: 800;
  color: var(--color-ink-900);
}

.admin-login__subtitle {
  margin: 0 0 20px;
  font-size: 13px;
  color: var(--color-ink-500);
}

.admin-login__form {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.admin-login__field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 12px;
  font-weight: 600;
  color: var(--color-ink-700);
}

.admin-login__input {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-inline: 12px;
  block-size: 40px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  color: var(--color-ink-400);
}

.admin-login__input input {
  flex: 1;
  border: none;
  outline: none;
  font-size: 13px;
  color: var(--color-ink-900);
  background: transparent;
}

.admin-login__submit {
  margin-block-start: 4px;
  block-size: 40px;
  border: none;
  border-radius: var(--radius-md);
  background-color: var(--color-primary);
  color: #ffffff;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}

.admin-login__submit:hover:not(:disabled) {
  background-color: var(--color-primary-hover);
}

.admin-login__submit:disabled {
  cursor: wait;
  opacity: 0.7;
}

.admin-login__error {
  margin: 0;
  padding: 10px 12px;
  border: 1px solid #fecaca;
  border-radius: var(--radius-md);
  font-size: 12px;
  font-weight: 600;
  color: var(--color-danger);
  background-color: var(--color-danger-bg);
}

.admin-login__back {
  display: block;
  margin-block-start: 18px;
  text-align: center;
  font-size: 12px;
  font-weight: 600;
  color: var(--color-ink-500);
}

.admin-login__back:hover {
  color: var(--color-primary);
}
</style>
