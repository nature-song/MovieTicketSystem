import type { LoginVO, UserVO } from '@/types/api'
import { request } from '@/utils/request'

export interface LoginPayload {
  phone: string
  password: string
}

export interface RegisterPayload {
  phone: string
  password: string
  nickname: string
}

export function loginApi(data: LoginPayload) {
  return request<LoginVO>({ url: '/auth/login', method: 'post', data })
}

export function registerApi(data: RegisterPayload) {
  return request<UserVO>({ url: '/auth/register', method: 'post', data })
}

export function meApi() {
  return request<UserVO>({ url: '/auth/me', method: 'get' })
}
