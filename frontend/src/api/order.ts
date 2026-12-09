import type { OrderListItemVO, OrderStatusCountVO, OrderVO, PageResult } from '@/types/api'
import { request } from '@/utils/request'

export interface CreateOrderPayload {
  scheduleId: number
  seatIds: number[]
  /** 使用的优惠券（t_user_coupon.id），不传表示不使用 */
  userCouponId?: number
}

export function createOrder(data: CreateOrderPayload) {
  return request<OrderVO>({ url: '/orders', method: 'post', data })
}

export function applyRefund(id: number, reason?: string) {
  return request<void>({ url: `/orders/${id}/refund`, method: 'post', params: { reason } })
}

export function cancelOrder(id: number) {
  return request<OrderVO>({ url: `/orders/${id}/cancel`, method: 'put' })
}

export function getOrder(id: string | number) {
  return request<OrderVO>({ url: `/orders/${id}`, method: 'get' })
}

export function listOrders(params: { status?: number; page?: number; size?: number }) {
  return request<PageResult<OrderListItemVO>>({ url: '/orders', method: 'get', params })
}

export function getOrderCounts() {
  return request<OrderStatusCountVO[]>({ url: '/orders/counts', method: 'get' })
}
