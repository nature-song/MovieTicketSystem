import type { ScheduleVO } from '@/types/api'
import { adminRequest } from '@/utils/adminRequest'

export interface ScheduleSavePayload {
  cinemaId?: number
  hallId: number
  movieId: number
  showDate: string
  startTime: string
  showType: number
  langType: number
  basePrice: number
}

export interface ScheduleBatchPayload {
  cinemaId?: number
  hallId: number
  movieId: number
  startDate: string
  endDate: string
  firstStart: string
  perDay: number
  intervalMin: number
  basePrice: number
  showType: number
  langType: number
}

export interface ScheduleBatchResult {
  created: number
  message: string
}

export function listAdminSchedules(params: {
  cinemaId?: number
  date?: string
  movieId?: number
  hallId?: number
  status?: number
}) {
  return adminRequest<ScheduleVO[]>({ url: '/schedules', method: 'get', params })
}

export function createSchedule(data: ScheduleSavePayload) {
  return adminRequest<ScheduleVO>({ url: '/schedules', method: 'post', data })
}

export function batchSchedules(data: ScheduleBatchPayload) {
  return adminRequest<ScheduleBatchResult>({ url: '/schedules/batch', method: 'post', data })
}

export function updateSchedulePrice(id: number, price: number) {
  return adminRequest<ScheduleVO>({
    url: `/schedules/${id}/price`,
    method: 'put',
    params: { price },
  })
}

export function updateScheduleStatus(id: number, status: number) {
  return adminRequest<void>({
    url: `/schedules/${id}/status`,
    method: 'put',
    params: { status },
  })
}
