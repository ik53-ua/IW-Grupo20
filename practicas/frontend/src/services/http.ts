import axios, { type AxiosError, type InternalAxiosRequestConfig } from 'axios'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import type { ApiError } from '@/types'

declare module 'axios' {
  export interface AxiosRequestConfig {
    /** Evita activar la barra de carga global para peticiones en segundo plano */
    skipGlobalLoading?: boolean
    /** Evita mostrar automáticamente el banner global de error */
    silentError?: boolean
  }
}

type UnauthorizedHandler = () => void
let onUnauthorized: UnauthorizedHandler | null = null

export function registerUnauthorizedHandler(handler: UnauthorizedHandler) {
  onUnauthorized = handler
}

export function normalizeApiError(error: unknown): ApiError {
  if (axios.isAxiosError(error)) {
    const axiosErr = error as AxiosError<{ detail?: string; message?: string; code?: string }>
    const status = axiosErr.response?.status ?? null
    const data = axiosErr.response?.data

    if (!axiosErr.response) {
      return {
        status: null,
        code: 'NETWORK_ERROR',
        message: 'No se pudo conectar con el servidor. Comprueba tu conexión e inténtalo de nuevo.',
      }
    }

    const fallbackMessages: Record<number, string> = {
      400: 'La solicitud contiene datos no válidos.',
      401: 'Tu sesión ha caducado o no tienes autorización. Inicia sesión de nuevo.',
      403: 'No tienes permisos para realizar esta acción.',
      404: 'El recurso solicitado no existe.',
      409: 'Conflicto al procesar la operación.',
      422: 'Revisa los campos del formulario.',
      500: 'Error interno del servidor. Inténtalo más tarde.',
    }

    return {
      status,
      code: data?.code ?? `HTTP_${status}`,
      message: data?.message ?? data?.detail ?? (status ? fallbackMessages[status] : undefined) ?? 'Ha ocurrido un error inesperado.',
      details: data,
    }
  }

  return {
    status: null,
    code: 'UNKNOWN_ERROR',
    message: error instanceof Error ? error.message : 'Ha ocurrido un error inesperado.',
  }
}

export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
})

http.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const authStore = useAuthStore()
    const uiStore = useUiStore()

    if (authStore.token) {
      config.headers.Authorization = `Bearer ${authStore.token}`
    }

    if (!config.skipGlobalLoading) {
      uiStore.startLoading()
    }

    return config
  },
  (error) => Promise.reject(normalizeApiError(error)),
)

http.interceptors.response.use(
  (response) => {
    const uiStore = useUiStore()
    if (!response.config.skipGlobalLoading) {
      uiStore.stopLoading()
    }
    return response
  },
  (error: AxiosError) => {
    const uiStore = useUiStore()
    const authStore = useAuthStore()

    if (!error.config?.skipGlobalLoading) {
      uiStore.stopLoading()
    }

    const normalized = normalizeApiError(error)

    // Solo cerramos sesión si el 401 corresponde a una petición autenticada;
    // un login fallido no debe redirigir ni borrar nada.
    if (normalized.status === 401 && authStore.isAuthenticated) {
      authStore.clearSession()
      onUnauthorized?.()
    }

    if (!error.config?.silentError) {
      uiStore.setError(normalized)
    }

    return Promise.reject(normalized)
  },
)

export default http
