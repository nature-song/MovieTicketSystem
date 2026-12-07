import type { PageResult } from '@/types/api'
import { adminRequest } from '@/utils/adminRequest'

export interface AdminLogVO {
  id: number
  adminId: number
  adminName: string | null
  opType: string
  target: string
  content: string
  ip: string | null
  createdAt: string
}

export function listAdminLogs(params: { page?: number; size?: number }) {
  return adminRequest<PageResult<AdminLogVO>>({ url: '/logs', method: 'get', params })
}
