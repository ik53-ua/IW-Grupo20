import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import type { AuthUser } from '@/types'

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
  }
})
