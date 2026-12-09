import type { PageResult } from '@/types/api'
import { adminRequest } from '@/utils/adminRequest'

export interface AdminCommentVO {
  id: number
  userId: number
  userNickname: string
  movieId: number
  movieTitle: string
  score: number
  content: string
  likeCount: number
  status: number
  createdAt: string
}

export function listAdminComments(params: { status?: number; page?: number; size?: number }) {
  return adminRequest<PageResult<AdminCommentVO>>({ url: '/comments', method: 'get', params })
}

export function updateCommentStatus(id: number, status: number) {
  return adminRequest<void>({ url: `/comments/${id}/status`, method: 'put', params: { status } })
}
