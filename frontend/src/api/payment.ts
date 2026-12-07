import type { OrderVO } from '@/types/api'
import { request } from '@/utils/request'

export interface PayPayload {
  orderId: number
  /** 1 模拟 / 2 支付宝 / 3 微信 */
  channel: number
}

export function payOrder(data: PayPayload) {
  return request<OrderVO>({
    url: `/orders/${data.orderId}/pay`,
    method: 'post',
    data: { channel: data.channel },
  })
}
