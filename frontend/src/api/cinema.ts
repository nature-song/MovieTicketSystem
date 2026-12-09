import { request } from '@/utils/request'

export interface PublicCinema {
  id: number
  name: string
  city: string | null
  address: string | null
  phone: string | null
  openTime: string | null
  closeTime: string | null
}

export function listPublicCinemas() {
  return request<PublicCinema[]>({ url: '/cinemas', method: 'get' })
}
