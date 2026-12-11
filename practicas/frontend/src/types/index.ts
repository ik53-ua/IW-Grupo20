export type UserRole = 'CLIENTE' | 'ADMIN'

export interface AuthUser {
  id: number
  nombre: string
  email: string
  rol: UserRole
}

export interface ApiError {
  status: number | null
  code: string
  message: string
  details?: unknown
}

export interface NavGenre {
  slug: string
  label: string
}

export * from './catalog'
