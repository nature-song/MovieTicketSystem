import type { ScheduleVO, SeatMapVO } from '@/types/api'
import { request } from '@/utils/request'

export function listSchedules(movieId: number, date: string, city?: string) {
  return request<ScheduleVO[]>({
    url: '/schedules',
    method: 'get',
    params: city ? { movieId, date, city } : { movieId, date },
  })
}

export function getSchedule(id: string | number) {
  return request<ScheduleVO>({ url: `/schedules/${id}`, method: 'get' })
}

export function getSeatMap(id: string | number) {
  return request<SeatMapVO>({ url: `/schedules/${id}/seats`, method: 'get' })
}
