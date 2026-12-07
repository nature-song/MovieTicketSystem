import type { AdminLoginVO, AdminVO } from '@/types/api'
import { adminRequest } from '@/utils/adminRequest'

export interface AdminLoginPayload {
  username: string
  password: string
}

export function adminLoginApi(data: AdminLoginPayload) {
  return adminRequest<AdminLoginVO>({ url: '/auth/login', method: 'post', data })
}

export function adminMeApi() {
  return adminRequest<AdminVO>({ url: '/auth/me', method: 'get' })
}
