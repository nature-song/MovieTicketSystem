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

export interface SeatLayoutVO {
  id: number
  hallId: number
  rowNo: number
  colNo: number
  /** 0 普通 / 1 情侣 / 2 无障碍 */
  seatType: number
  /** 1 可售 / 0 停用 */
  status: number
}

export function getSeatLayout(hallId: number) {
  return adminRequest<SeatLayoutVO[]>({ url: `/halls/${hallId}/seat-layout`, method: 'get' })
}

export function updateSeat(id: number, seatType: number, status: number) {
  return adminRequest<SeatLayoutVO>({
    url: `/seats/${id}`,
    method: 'put',
    data: { seatType, status },
  })
}
