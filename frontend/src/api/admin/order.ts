import type { PageResult } from '@/types/api'
import { adminRequest } from '@/utils/adminRequest'

export interface AdminOrderVO {
  id: number
  orderNo: string
  userId: number
  userPhone: string
  userNickname: string
  cinemaId: number
  cinemaName: string
  movieTitle: string
  hallName: string
  showDate: string
  startTime: string
  ticketCount: number
  totalAmount: number
  payAmount: number
  status: number
  pickupCode: string | null
  payTime: string | null
  expireTime: string
  createdAt: string
}

export interface AdminOrderQuery {
  orderNo?: string
  phone?: string
  cinemaId?: number
  status?: number
  startDate?: string
  endDate?: string
  page?: number
  size?: number
}

export function listAdminOrders(params: AdminOrderQuery) {
  return adminRequest<PageResult<AdminOrderVO>>({ url: '/orders', method: 'get', params })
}

export function getAdminOrder(id: number) {
  return adminRequest<AdminOrderVO>({ url: `/orders/${id}`, method: 'get' })
}

export function cancelAdminOrder(id: number) {
  return adminRequest<void>({ url: `/orders/${id}/cancel`, method: 'put' })
}

export function verifyAdminOrder(id: number) {
  return adminRequest<void>({ url: `/orders/${id}/verify`, method: 'put' })
}
