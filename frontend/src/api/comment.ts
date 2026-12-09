import { request } from '@/utils/request'

export interface MovieComment {
  id: number
  userId: number
  userNickname: string
  userAvatar: string | null
  score: number
  content: string
  likeCount: number
  createdAt: string
  status?: number
}

export interface CommentEligibility {
  canReview: boolean
  reason: string | null
  myComment: MovieComment | null
}

export function listMovieComments(movieId: number) {
  return request<MovieComment[]>({ url: `/movies/${movieId}/comments`, method: 'get' })
}

export function getCommentEligibility(movieId: number) {
  return request<CommentEligibility>({
    url: '/comments/eligibility',
    method: 'get',
    params: { movieId },
  })
}

export function createComment(movieId: number, score: number, content: string) {
  return request<MovieComment>({
    url: '/comments',
    method: 'post',
    data: { movieId, score, content },
  })
}
