import http from './http'
import type { AuthUser } from '@/types'

export interface LoginPayload {
  email: string
  password: string
}

export interface RegisterPayload {
  email: string
  password: string
  nombre: string
  apellidos?: string
  telefono?: string
}

export interface AuthUserResponse extends AuthUser {
  apellidos: string | null
  activo: boolean
  fecha_registro: string
}

export interface TokenResponse {
  access_token: string
  token_type: 'bearer'
  expires_in: number
  user: AuthUserResponse
}

export async function loginRequest(payload: LoginPayload): Promise<TokenResponse> {
  const { data } = await http.post<TokenResponse>('/auth/login', payload, {
    skipGlobalLoading: true,
    silentError: true,
  })
  return data
}

export async function registerRequest(payload: RegisterPayload): Promise<AuthUserResponse> {
  const { data } = await http.post<AuthUserResponse>('/auth/register', payload, {
    skipGlobalLoading: true,
    silentError: true,
  })
  return data
}

export async function logoutRequest(): Promise<void> {
  await http.post('/auth/logout', null, {
    skipGlobalLoading: true,
    silentError: true,
  })
}

export async function meRequest(): Promise<AuthUserResponse> {
  const { data } = await http.get<AuthUserResponse>('/auth/me', {
    skipGlobalLoading: true,
    silentError: true,
  })
  return data
}
