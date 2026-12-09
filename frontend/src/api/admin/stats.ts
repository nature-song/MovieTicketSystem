import type { StatsOverviewVO } from '@/types/api'
import { adminRequest } from '@/utils/adminRequest'

export interface DailyBoxOffice {
  showDate: string
  orderCount: number
  ticketCount: number
  boxOffice: number
}

export interface MovieBoxOffice {
  movieId: number
  movieTitle: string
  orderCount: number
  ticketCount: number
  boxOffice: number
}

export function getStatsOverview() {
  return adminRequest<StatsOverviewVO>({ url: '/stats/overview', method: 'get' })
}

export function getBoxOfficeTrend(days = 30) {
  return adminRequest<DailyBoxOffice[]>({ url: '/stats/box-office', method: 'get', params: { days } })
}

export function getMovieBoxOffice(days = 30) {
  return adminRequest<MovieBoxOffice[]>({ url: '/stats/movies', method: 'get', params: { days } })
}
