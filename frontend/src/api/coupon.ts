import type { UserCouponVO } from '@/types/api'
import { request } from '@/utils/request'

export function listMyCoupons(status?: number) {
  return request<UserCouponVO[]>({
    url: '/user/coupons',
    method: 'get',
    params: status === undefined ? undefined : { status },
  })
}

export interface ClaimableCoupon {
  id: number
  couponNo: string
  name: string
  couponType: number
  faceValue: number
  discountRate: number | null
  minAmount: number
  validStart: string
  validEnd: string
  scopeType: number
  movieId: number | null
  movieTitle: string | null
  remainQty: number
  claimed: boolean
}

export function listClaimableCoupons() {
  return request<ClaimableCoupon[]>({ url: '/coupons/claimable', method: 'get' })
}

export function claimCoupon(id: number) {
  return request<void>({ url: `/coupons/${id}/claim`, method: 'post' })
}
