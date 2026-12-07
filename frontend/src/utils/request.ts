import axios, { type AxiosRequestConfig } from 'axios'

import { t, translateApiError } from '@/i18n'
import type { ApiResult } from '@/types/api'
import { message } from '@/utils/notify'

export const TOKEN_KEY = 'cinema_token'

const service = axios.create({
  baseURL: '/api/v1',
  timeout: 15000,
})

service.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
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
      localStorage.removeItem(TOKEN_KEY)
      message.error(t('error.sessionExpired'))
      if (!window.location.pathname.startsWith('/login')) {
        window.location.assign('/login')
      }
    } else {
      const body = error.response?.data as { code?: number; message?: string } | undefined
      const text = body?.code
        ? translateApiError(body.code, body.message ?? '')
        : t('error.network')
      message.error(text)
    }
    return Promise.reject(error)
  },
)

/**
 * 发起请求并拆出业务数据。
 * 业务码非 200 时抛出异常，页面可通过 try/catch 决定是否继续。
 */
export async function request<T>(config: AxiosRequestConfig): Promise<T> {
  const response = await service.request<ApiResult<T>>(config)
  const body = response.data

  if (body.code !== 200) {
    message.error(translateApiError(body.code, body.message || t('error.4001')))
    throw new Error(body.message || 'request failed')
  }
  return body.data
}
