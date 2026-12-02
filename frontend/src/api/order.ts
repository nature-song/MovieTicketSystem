import type { OrderVO } from '@/types/api'
import { request } from '@/utils/request'

export interface CreateOrderPayload {
  scheduleId: number
  seatIds: number[]
}

export function createOrder(data: CreateOrderPayload) {
  return request<OrderVO>({ url: '/orders', method: 'post', data })
}

export function getOrder(id: string | number) {
  return request<OrderVO>({ url: `/orders/${id}`, method: 'get' })
}
