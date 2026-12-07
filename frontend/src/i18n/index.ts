import { createI18n } from 'vue-i18n'

import enUS from './en-US'
import zhCN from './zh-CN'

export type Locale = 'zh-CN' | 'en-US'

const STORAGE_KEY = 'cinema_locale'

function detectLocale(): Locale {
  const saved = localStorage.getItem(STORAGE_KEY)
  if (saved === 'zh-CN' || saved === 'en-US') {
    return saved
  }
  return navigator.language.toLowerCase().startsWith('zh') ? 'zh-CN' : 'en-US'
}

const i18n = createI18n({
  legacy: false,
  locale: detectLocale(),
  fallbackLocale: 'en-US',
  messages: {
    'zh-CN': zhCN,
    'en-US': enUS,
  },
})

document.documentElement.lang = i18n.global.locale.value

export function setLocale(locale: Locale) {
  i18n.global.locale.value = locale
  localStorage.setItem(STORAGE_KEY, locale)
  document.documentElement.lang = locale
}

export function getLocale(): Locale {
  return i18n.global.locale.value as Locale
}

/**
 * 接口业务错误的多语言转换。
 *
 * 中文环境直接使用后端返回的文案（更具体，能带上字段级提示）；
 * 英文环境按错误码查表，避免把中文提示抛给外国用户。
 */
export function translateApiError(code: number | string, fallback: string): string {
  if (getLocale() === 'zh-CN') {
    return fallback
  }
  const key = `error.${code}`
  return i18n.global.te(key) ? i18n.global.t(key) : fallback
}

/** 供非组件环境（如请求拦截器）使用的翻译函数 */
export function t(key: string, named?: Record<string, unknown>): string {
  return i18n.global.t(key, named ?? {})
}

export default i18n
