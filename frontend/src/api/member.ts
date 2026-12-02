import type { MemberLevelVO, MemberProgressVO } from '@/types/api'
import { request } from '@/utils/request'

export function getMemberLevels() {
  return request<MemberLevelVO[]>({ url: '/members/levels', method: 'get' })
}

export function getMemberProgress() {
  return request<MemberProgressVO>({ url: '/members/me/progress', method: 'get' })
}
