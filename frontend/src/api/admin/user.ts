import type { PageResult } from '@/types/api'
import { adminRequest } from '@/utils/adminRequest'

export interface AdminUserVO {
  id: number
  userNo: string
  phone: string
  nickname: string
  levelName: string | null
  points: number
  totalConsume: number
  status: number
  createdAt: string
}

export function listAdminUsers(params: { keyword?: string; page?: number; size?: number }) {
  return adminRequest<PageResult<AdminUserVO>>({ url: '/users', method: 'get', params })
}

export function updateUserStatus(id: number, status: number) {
  return adminRequest<void>({ url: `/users/${id}/status`, method: 'put', params: { status } })
}
