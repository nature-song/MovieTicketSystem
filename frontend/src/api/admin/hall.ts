import type { HallVO, SeatLiteVO } from '@/types/admin'
import { adminRequest } from '@/utils/adminRequest'

export interface HallSavePayload {
  cinemaId?: number
  name: string
  hallType: number
  rowCount: number
  colCount: number
  coupleRows: number[]
  accessibleRows: number[]
}

export function listHalls(cinemaId?: number) {
  return adminRequest<HallVO[]>({ url: '/halls', method: 'get', params: { cinemaId } })
}

export function createHall(data: HallSavePayload) {
  return adminRequest<HallVO>({ url: '/halls', method: 'post', data })
}

export function updateHall(id: number, data: HallSavePayload) {
  return adminRequest<HallVO>({ url: `/halls/${id}`, method: 'put', data })
}

export function updateHallStatus(id: number, status: number) {
  return adminRequest<void>({ url: `/halls/${id}/status`, method: 'put', params: { status } })
}

export function listHallSeats(id: number) {
  return adminRequest<SeatLiteVO[]>({ url: `/halls/${id}/seats`, method: 'get' })
}
