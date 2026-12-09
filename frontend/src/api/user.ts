import type { UserProfileVO } from '@/types/api'
import { request } from '@/utils/request'

export interface ProfileUpdatePayload {
  nickname: string
  avatar: string | null
  gender: number
  birthday: string | null
  email: string | null
}

export interface PasswordChangePayload {
  oldPassword: string
  newPassword: string
}

export function getProfile() {
  return request<UserProfileVO>({ url: '/user/profile', method: 'get' })
}

export function updateProfile(data: ProfileUpdatePayload) {
  return request<UserProfileVO>({ url: '/user/profile', method: 'put', data })
}

export function changePassword(data: PasswordChangePayload) {
  return request<void>({ url: '/user/password', method: 'put', data })
}

export function uploadAvatar(file: File) {
  const form = new FormData()
  form.append('file', file)
  return request<UserProfileVO>({
    url: '/user/avatar',
    method: 'post',
    data: form,
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}
