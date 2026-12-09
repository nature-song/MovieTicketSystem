import { createI18n } from 'vue-i18n'

import zhCN from './zh-CN'

/**
 * 系统仅提供中文界面。
 *
 * 早期做过中英双语，但实际使用中英文只是增加维护成本与出错面，
 * 交付场景也只需要中文，因此这里保留 i18n 基础设施（组件中的 t() 调用不变），
 * 只保留一份中文文案，去掉语言切换与本地存储。
 */
const i18n = createI18n({
  legacy: false,
  locale: 'zh-CN',
  fallbackLocale: 'zh-CN',
  messages: {
    'zh-CN': zhCN,
  },
})

document.documentElement.lang = 'zh-CN'

/** 兼容旧调用：不再支持切换语言 */
export function setLocale(_locale?: string) {
  // 已固定为中文，保留空实现避免调用方报错
}

/** 供非组件环境（如请求拦截器）使用的翻译函数 */
export function t(key: string, named?: Record<string, unknown>): string {
  return i18n.global.t(key, named ?? {})
}

/**
 * 接口业务错误文案。
 * 中文环境直接使用后端返回的文案，能带上字段级提示。
 */
export function translateApiError(_code: number | string, fallback: string): string {
  return fallback
}

export default i18n
