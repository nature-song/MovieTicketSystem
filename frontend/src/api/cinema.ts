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

export function listPublicCinemas(city?: string) {
  return request<PublicCinema[]>({
    url: '/cinemas',
    method: 'get',
    params: city ? { city } : undefined,
  })
}

export function listCinemaCities() {
  return request<string[]>({ url: '/cinemas/cities', method: 'get' })
}
