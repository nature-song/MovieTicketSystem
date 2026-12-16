import type { PageResult } from '@/types/api'
import { adminRequest } from '@/utils/adminRequest'

export interface AdminCouponVO {
  id: number
  couponNo: string
  name: string
  /** 1 满减 / 2 折扣 / 3 立减 */
  couponType: number
  faceValue: number | null
  discountRate: number | null
  minAmount: number
  validStart: string
  validEnd: string
  totalQty: number
  remainQty: number
  /** 0 全场通用 / 1 指定影片 */
  scopeType: number
  movieId: number | null
  movieTitle: string | null
  status: number
  createdAt: string
  claimedCount: number
  usedCount: number
  expiredCount: number
  unusedCount: number
  discountTotal: number
  orderCount: number
  /** 0 未开始 / 1 进行中 / 2 已结束 / 3 已停发 */
  state: number
}

export interface CouponSavePayload {
  name: string
  couponType: number
  faceValue: number
  discountRate: number | null
  minAmount: number
  validStart: string
  validEnd: string
  totalQty: number
  scopeType: number
  movieId: number | null
  /** 仅新建时生效：1 立即上架 / 0 暂不上架 */
  status?: number
}

export function listAdminCoupons(params: {
  keyword?: string
  status?: number
  page?: number
  size?: number
}) {
  return adminRequest<PageResult<AdminCouponVO>>({ url: '/coupons', method: 'get', params })
}

export function createAdminCoupon(data: CouponSavePayload) {
  return adminRequest<AdminCouponVO>({ url: '/coupons', method: 'post', data })
}

export function updateAdminCoupon(id: number, data: CouponSavePayload) {
  return adminRequest<AdminCouponVO>({ url: `/coupons/${id}`, method: 'put', data })
}

export function updateAdminCouponStatus(id: number, status: number) {
  return adminRequest<void>({ url: `/coupons/${id}/status`, method: 'put', params: { status } })
}
