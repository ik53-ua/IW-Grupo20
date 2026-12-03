<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { Lock, Mail } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const isDev = import.meta.env.DEV
const email = ref('')
const password = ref('')

function handlePreviewLogin(role: 'CLIENTE' | 'ADMIN') {
  authStore.setSession(`preview-jwt-${role.toLowerCase()}`, {
    id: role === 'ADMIN' ? 1 : 2,
    nombre: role === 'ADMIN' ? 'Grupo 20 Admin' : 'Cliente Demo',
    email: role === 'ADMIN' ? 'admin@modahub.es' : 'cliente@modahub.es',
    rol: role,
  })
  authStore.setCounts({ wishlist: 3, cart: 2 })
  const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/'
  router.push(redirect)
}
</script>

<template>
  <section class="auth-page">
    <div class="auth-card">
      <h1 class="auth-card__title">Iniciar Sesión</h1>
      <p class="auth-card__subtitle">
        Accede a tu cuenta MODAHUB para gestionar tu carrito, lista de deseos y pedidos.
      </p>

      <form class="auth-form" @submit.prevent="handlePreviewLogin('CLIENTE')">
        <label class="auth-field">
          <span class="auth-field__label">Correo electrónico</span>
          <div class="auth-field__box">
            <Mail :size="15" aria-hidden="true" />
            <input
              v-model="email"
              type="email"
              placeholder="cliente@modahub.es"
              autocomplete="email"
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
            />
          </div>
        </label>

        <button type="submit" class="auth-submit">Entrar</button>
      </form>

      <div v-if="isDev" class="auth-dev">
        <p class="auth-dev__label">Vista previa local (Issue #9 · antes de conectar JWT en #10):</p>
        <div class="auth-dev__actions">
          <button type="button" class="auth-dev__btn" @click="handlePreviewLogin('CLIENTE')">
            Simular Cliente
          </button>
          <button type="button" class="auth-dev__btn" @click="handlePreviewLogin('ADMIN')">
            Simular Admin
          </button>
        </div>
      </div>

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

.auth-submit:hover {
  background-color: var(--color-primary-hover);
}

.auth-dev {
  margin-block-start: 20px;
  padding: 12px;
  border-radius: var(--radius-md);
  background-color: var(--color-primary-tint);
  border: 1px solid var(--color-primary-soft);
}

.auth-dev__label {
  margin: 0 0 8px;
  font-size: 11px;
  font-weight: 600;
  color: var(--color-primary-hover);
}

.auth-dev__actions {
  display: flex;
  gap: 8px;
}

.auth-dev__btn {
  flex: 1;
  padding: 7px 10px;
  border: 1px solid var(--color-primary-soft);
  border-radius: var(--radius-sm);
  background-color: #ffffff;
  color: var(--color-primary-hover);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.auth-dev__btn:hover {
  background-color: var(--color-primary-soft);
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
