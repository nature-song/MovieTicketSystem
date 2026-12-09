import type { UserCouponVO } from '@/types/api'
import { request } from '@/utils/request'

export function listMyCoupons(status?: number) {
  return request<UserCouponVO[]>({
    url: '/user/coupons',
    method: 'get',
    params: status === undefined ? undefined : { status },
  })
}
