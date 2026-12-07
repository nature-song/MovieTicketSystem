import type { MovieVO, PageResult } from '@/types/api'
import { adminRequest } from '@/utils/adminRequest'

export interface MovieSavePayload {
  title: string
  genre: string
  director: string
  actors: string
  country: string
  language: string
  duration: number
  releaseDate: string
  offlineDate: string | null
  intro: string
}

export function listAdminMovies(params: {
  keyword?: string
  status?: number
  period?: string
  page?: number
  size?: number
}) {
  return adminRequest<PageResult<MovieVO>>({ url: '/movies', method: 'get', params })
}

export function createMovie(data: MovieSavePayload) {
  return adminRequest<MovieVO>({ url: '/movies', method: 'post', data })
}

export function updateMovie(id: number, data: MovieSavePayload) {
  return adminRequest<MovieVO>({ url: `/movies/${id}`, method: 'put', data })
}

export function updateMovieStatus(id: number, status: number) {
  return adminRequest<void>({ url: `/movies/${id}/status`, method: 'put', params: { status } })
}

export function uploadMoviePoster(id: number, file: File) {
  const form = new FormData()
  form.append('file', file)
  return adminRequest<string>({
    url: `/movies/${id}/poster`,
    method: 'post',
    data: form,
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function releaseMovie(id: number) {
  return adminRequest<MovieVO>({ url: `/movies/${id}/release`, method: 'put' })
}
