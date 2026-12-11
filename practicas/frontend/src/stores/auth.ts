import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import type { AuthUser } from '@/types'
import {
  loginRequest,
  logoutRequest,
  meRequest,
  registerRequest,
  type AuthUserResponse,
  type RegisterPayload,
} from '@/services/auth'

const TOKEN_KEY = 'modahub_access_token'
const USER_KEY = 'modahub_user'

function loadStoredUser(): AuthUser | null {
  try {
    const raw = localStorage.getItem(USER_KEY)
    return raw ? (JSON.parse(raw) as AuthUser) : null
  } catch {
    localStorage.removeItem(USER_KEY)
    return null
  }
}

function toAuthUser(user: AuthUserResponse): AuthUser {
  return {
    id: user.id,
    nombre: user.nombre,
    email: user.email,
    rol: user.rol,
  }
}

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem(TOKEN_KEY))
  const user = ref<AuthUser | null>(loadStoredUser())
  const wishlistCount = ref<number>(0)
  const cartCount = ref<number>(0)

  const isAuthenticated = computed(() => Boolean(token.value))
  const isAdmin = computed(() => user.value?.rol === 'ADMIN')

  function setSession(newToken: string, newUser: AuthUser | null = null) {
    token.value = newToken
    user.value = newUser
    localStorage.setItem(TOKEN_KEY, newToken)
    if (newUser) {
      localStorage.setItem(USER_KEY, JSON.stringify(newUser))
    } else {
      localStorage.removeItem(USER_KEY)
    }
  }

  function clearSession() {
    token.value = null
    user.value = null
    wishlistCount.value = 0
    cartCount.value = 0
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
  }

  function setCounts(counts: { wishlist?: number; cart?: number }) {
    if (typeof counts.wishlist === 'number') wishlistCount.value = counts.wishlist
    if (typeof counts.cart === 'number') cartCount.value = counts.cart
  }

  async function login(email: string, password: string): Promise<AuthUserResponse> {
    const data = await loginRequest({ email, password })
    setSession(data.access_token, toAuthUser(data.user))
    return data.user
  }

  async function register(payload: RegisterPayload): Promise<AuthUserResponse> {
    return registerRequest(payload)
  }

  async function logout(): Promise<void> {
    try {
      if (token.value) {
        await logoutRequest()
      }
    } catch {
      // Si el token ya caducó o no hay red, cerramos la sesión local igualmente.
    } finally {
      clearSession()
    }
  }

  async function refreshUser(): Promise<AuthUserResponse | null> {
    if (!token.value) return null
    const data = await meRequest()
    const authUser = toAuthUser(data)
    user.value = authUser
    localStorage.setItem(USER_KEY, JSON.stringify(authUser))
    return data
  }

  return {
    token,
    user,
    wishlistCount,
    cartCount,
    isAuthenticated,
    isAdmin,
    setSession,
    clearSession,
    setCounts,
    login,
    register,
    logout,
    refreshUser,
  }
})
