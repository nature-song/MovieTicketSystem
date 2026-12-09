import type { AdminVO } from '@/types/api'
import { adminRequest } from '@/utils/adminRequest'

export interface AdminSavePayload {
  username: string
  password: string
  realName: string
  role: number
  cinemaId: number | null
}

export function listAdmins() {
  return adminRequest<AdminVO[]>({ url: '/admins', method: 'get' })
}

export function createAdmin(data: AdminSavePayload) {
  return adminRequest<AdminVO>({ url: '/admins', method: 'post', data })
}

export function updateAdminStatus(id: number, status: number) {
  return adminRequest<void>({ url: `/admins/${id}/status`, method: 'put', params: { status } })
}

export function resetAdminPassword(id: number, password: string) {
  return adminRequest<void>({ url: `/admins/${id}/password`, method: 'put', data: { password } })
}
