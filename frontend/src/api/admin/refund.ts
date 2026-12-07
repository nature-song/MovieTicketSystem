import type { PageResult } from '@/types/api'
import { adminRequest } from '@/utils/adminRequest'

export interface AdminRefundVO {
  id: number
  refundNo: string
  orderId: number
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
  refundAmount: number
  reason: string
  status: number
  auditAdminName: string | null
  auditRemark: string | null
  auditTime: string | null
  createdAt: string
}

export function listAdminRefunds(params: {
  status?: number
  cinemaId?: number
  page?: number
  size?: number
}) {
  return adminRequest<PageResult<AdminRefundVO>>({ url: '/refunds', method: 'get', params })
}

export function auditRefund(id: number, result: number, remark: string) {
  return adminRequest<void>({
    url: `/refunds/${id}/audit`,
    method: 'post',
    data: { result, remark },
  })
}
