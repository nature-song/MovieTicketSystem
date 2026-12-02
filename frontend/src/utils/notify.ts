import { createDiscreteApi } from 'naive-ui'

/**
 * 脱离组件树的消息提示，供请求拦截器等非组件代码使用。
 */
export const { message } = createDiscreteApi(['message'])
