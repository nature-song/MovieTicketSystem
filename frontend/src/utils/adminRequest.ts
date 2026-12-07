import axios, { type AxiosRequestConfig } from 'axios'

import type { ApiResult } from '@/types/api'
import { message } from '@/utils/notify'

/** 管理员令牌与用户令牌分开存放，互不影响 */
export const ADMIN_TOKEN_KEY = 'cinema_admin_token'

const service = axios.create({
  baseURL: '/api/v1/admin',
  timeout: 15000,
})

service.interceptors.request.use((config) => {
  const token = localStorage.getItem(ADMIN_TOKEN_KEY)
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

service.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status
    if (status === 401) {
      localStorage.removeItem(ADMIN_TOKEN_KEY)
      message.error('登录已过期，请重新登录')
      if (!window.location.pathname.startsWith('/admin/login')) {
        window.location.assign('/admin/login')
      }
    } else if (status === 403) {
      message.error('没有管理权限')
    } else {
      const body = error.response?.data as { message?: string } | undefined
      message.error(body?.message ?? '网络异常，请稍后再试')
    }
    return Promise.reject(error)
  },
)

export async function adminRequest<T>(config: AxiosRequestConfig): Promise<T> {
  const response = await service.request<ApiResult<T>>(config)
  const body = response.data

  if (body.code !== 200) {
    message.error(body.message || '操作失败')
    throw new Error(body.message || 'request failed')
  }
  return body.data
}
