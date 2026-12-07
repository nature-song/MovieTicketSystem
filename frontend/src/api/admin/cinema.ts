import type { CinemaVO } from '@/types/admin'
import { adminRequest } from '@/utils/adminRequest'

export interface CinemaSavePayload {
  name: string
  city: string
  address: string
  phone: string
  openTime: string
  closeTime: string
  intro: string
}

export function listCinemas() {
  return adminRequest<CinemaVO[]>({ url: '/cinemas', method: 'get' })
}

export function createCinema(data: CinemaSavePayload) {
  return adminRequest<CinemaVO>({ url: '/cinemas', method: 'post', data })
}

export function updateCinema(id: number, data: CinemaSavePayload) {
  return adminRequest<CinemaVO>({ url: `/cinemas/${id}`, method: 'put', data })
}

export function updateCinemaStatus(id: number, status: number) {
  return adminRequest<void>({ url: `/cinemas/${id}/status`, method: 'put', params: { status } })
}
