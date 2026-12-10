import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import type { ApiError } from '@/types'

export const useUiStore = defineStore('ui', () => {
  const pendingRequests = ref(0)
  const globalError = ref<ApiError | null>(null)

  const isLoading = computed(() => pendingRequests.value > 0)

  function startLoading() {
    pendingRequests.value += 1
  }

  function stopLoading() {
    pendingRequests.value = Math.max(0, pendingRequests.value - 1)
  }

  function setError(error: ApiError | string) {
    if (typeof error === 'string') {
      globalError.value = { status: null, code: 'CLIENT_ERROR', message: error }
      return
    }
    globalError.value = error
  }

  function clearError() {
    globalError.value = null
  }

  return {
    pendingRequests,
    isLoading,
    globalError,
    startLoading,
    stopLoading,
    setError,
    clearError,
  }
})
