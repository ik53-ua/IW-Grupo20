export type UserRole = 'CLIENTE' | 'ADMIN'

export interface AuthUser {
  id: number
  nombre: string
  email: string
  rol: UserRole
}
