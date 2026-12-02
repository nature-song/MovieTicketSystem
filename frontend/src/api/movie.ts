import type { MovieVO, PageResult } from '@/types/api'
import { request } from '@/utils/request'

export type MovieState = 'showing' | 'upcoming' | 'all'

export interface MovieQuery {
  keyword?: string
  state?: MovieState
  page?: number
  size?: number
}

export function listMovies(params: MovieQuery) {
  return request<PageResult<MovieVO>>({ url: '/movies', method: 'get', params })
}

export function getMovie(id: string | number) {
  return request<MovieVO>({ url: `/movies/${id}`, method: 'get' })
}
