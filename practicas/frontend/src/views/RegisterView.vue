<script setup lang="ts">
import { computed, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { Check, Lock, Mail, Phone, User, X } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import type { ApiError } from '@/types'
import { evaluatePassword } from '@/utils/passwordPolicy'

const router = useRouter()
const authStore = useAuthStore()

const nombre = ref('')
const apellidos = ref('')
const email = ref('')
const telefono = ref('')
const password = ref('')
const passwordConfirm = ref('')
const loading = ref(false)
const errorMessage = ref('')

const passwordEvaluation = computed(() => evaluatePassword(password.value))
const passwordsMatch = computed(() => password.value === passwordConfirm.value)

function validate(): string | null {
  if (!passwordEvaluation.value.isValid) {
    return 'La contraseña aún no cumple todos los requisitos de seguridad.'
  }
  if (!passwordsMatch.value) {
    return 'Las contraseñas no coinciden.'
  }
  return null
}

async function handleRegister() {
  errorMessage.value = validate() ?? ''
  if (errorMessage.value) return

  loading.value = true
  try {
    await authStore.register({
      email: email.value.trim(),
      password: password.value,
      nombre: nombre.value.trim(),
      apellidos: apellidos.value.trim() || undefined,
      telefono: telefono.value.trim() || undefined,
    })
    // Tras el alta, iniciamos sesión automáticamente.
    await authStore.login(email.value.trim(), password.value)
    await router.push({ name: 'home' })
  } catch (error) {
    errorMessage.value = (error as ApiError).message || 'No se pudo crear la cuenta.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section class="auth-page">
    <div class="auth-card">
      <h1 class="auth-card__title">Crear Cuenta</h1>
      <p class="auth-card__subtitle">
        Regístrate para guardar tus deseos, gestionar el carrito y seguir tus pedidos.
      </p>

      <form class="auth-form" @submit.prevent="handleRegister">
        <div class="auth-row">
          <label class="auth-field">
            <span class="auth-field__label">Nombre</span>
            <div class="auth-field__box">
              <User :size="15" aria-hidden="true" />
              <input
                v-model="nombre"
                type="text"
                placeholder="Lucía"
                autocomplete="given-name"
                maxlength="80"
                required
              />
            </div>
          </label>

          <label class="auth-field">
            <span class="auth-field__label">Apellidos</span>
            <div class="auth-field__box">
              <input
                v-model="apellidos"
                type="text"
                placeholder="Navarro Soler"
                autocomplete="family-name"
                maxlength="120"
              />
            </div>
          </label>
        </div>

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
          <span class="auth-field__label">Teléfono (opcional)</span>
          <div class="auth-field__box">
            <Phone :size="15" aria-hidden="true" />
            <input
              v-model="telefono"
              type="tel"
              placeholder="600 000 000"
              autocomplete="tel"
              maxlength="20"
            />
          </div>
        </label>

        <div class="auth-row">
          <label class="auth-field">
            <span class="auth-field__label">Contraseña</span>
            <div class="auth-field__box">
              <Lock :size="15" aria-hidden="true" />
              <input
                v-model="password"
                type="password"
                placeholder="Mínimo 8 caracteres"
                autocomplete="new-password"
                minlength="8"
                required
              />
            </div>
          </label>

          <label class="auth-field">
            <span class="auth-field__label">Repetir contraseña</span>
            <div class="auth-field__box">
              <Lock :size="15" aria-hidden="true" />
              <input
                v-model="passwordConfirm"
                type="password"
                placeholder="Repite la contraseña"
                autocomplete="new-password"
                minlength="8"
                required
              />
            </div>
          </label>
        </div>

        <ul class="password-checks" aria-live="polite">
          <li
            v-for="check in passwordEvaluation.checks"
            :key="check.id"
            :class="{ 'is-ok': check.passed }"
          >
            <Check v-if="check.passed" :size="13" aria-hidden="true" />
            <X v-else :size="13" aria-hidden="true" />
            {{ check.label }}
          </li>
        </ul>

        <div
          class="password-meter"
          role="progressbar"
          aria-label="Seguridad de la contraseña"
          aria-valuemin="0"
          aria-valuemax="5"
          :aria-valuenow="passwordEvaluation.score"
        >
          <span
            class="password-meter__bar"
            :class="`password-meter__bar--${passwordEvaluation.score}`"
          />
        </div>

        <p v-if="passwordConfirm && !passwordsMatch" class="password-hint" role="status">
          Las contraseñas no coinciden.
        </p>

        <p v-if="errorMessage" class="auth-error" role="alert">{{ errorMessage }}</p>

        <button
          type="submit"
          class="auth-submit"
          :disabled="loading || !passwordEvaluation.isValid"
        >
          {{ loading ? 'Creando cuenta…' : 'Crear cuenta' }}
        </button>
      </form>

      <p class="auth-card__footer">
        ¿Ya tienes cuenta?
        <RouterLink :to="{ name: 'login' }" class="auth-card__link">Inicia sesión</RouterLink>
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
  max-inline-size: 520px;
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

.auth-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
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
  min-inline-size: 0;
  border: none;
  outline: none;
  font-size: 13px;
  color: var(--color-ink-900);
  background: transparent;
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

.password-checks {
  display: grid;
  gap: 4px;
  margin: 0;
  padding: 0;
  list-style: none;
  font-size: 12px;
  color: var(--color-ink-500);
}

.password-checks li {
  display: flex;
  gap: 6px;
  align-items: center;
}

.password-checks li.is-ok {
  color: var(--color-success);
}

.password-meter {
  block-size: 6px;
  overflow: hidden;
  border-radius: var(--radius-full);
  background-color: var(--color-surface-muted);
}

.password-meter__bar {
  display: block;
  block-size: 100%;
  inline-size: 0;
  border-radius: inherit;
  background-color: var(--color-danger);
  transition: inline-size 0.2s ease, background-color 0.2s ease;
}

.password-meter__bar--1,
.password-meter__bar--2 {
  inline-size: 40%;
  background-color: var(--color-danger);
}

.password-meter__bar--3 {
  inline-size: 60%;
  background-color: var(--color-warning-accent);
}

.password-meter__bar--4 {
  inline-size: 80%;
  background-color: var(--color-success);
}

.password-meter__bar--5 {
  inline-size: 100%;
  background-color: var(--color-success);
}

.password-hint {
  margin: 0;
  font-size: 12px;
  font-weight: 600;
  color: var(--color-danger);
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
