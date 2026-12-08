import http from './http'

export interface HealthResponse {
  status: 'ok' | 'degraded'
  service: string
  version: string
  environment: string
  database: 'ok' | 'error'
  timestamp: string
}

/**
 * Consulta el endpoint de salud del backend.
 * La URL base del cliente HTTP ya incluye el prefijo /api.
 */
export async function fetchHealth(): Promise<HealthResponse> {
  const { data } = await http.get<HealthResponse>('/health', {
    skipGlobalLoading: true,
    silentError: true,
  })

  return data
}
