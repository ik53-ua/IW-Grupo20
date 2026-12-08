const rawBaseUrl = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export const API_BASE_URL = rawBaseUrl.replace(/\/+$/, '')

/**
 * Consulta el endpoint de salud del backend.
 * Devuelve también la respuesta cuando el backend responde 503 (BD caída),
 * para poder distinguir "API inaccesible" de "API viva pero sin PostgreSQL".
 */
export async function fetchHealth(signal) {
  const response = await fetch(`${API_BASE_URL}/api/health`, {
    method: 'GET',
    headers: { Accept: 'application/json' },
    signal,
  })

  const data = await response.json().catch(() => null)

  return {
    ok: response.ok,
    status: response.status,
    data,
  }
}
