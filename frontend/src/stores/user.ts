import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { loginApi, meApi } from '@/api/auth'
import type { UserVO } from '@/types/api'
import { TOKEN_KEY } from '@/utils/request'

export const useUserStore = defineStore('user', () => {
  const token = ref<string>(localStorage.getItem(TOKEN_KEY) ?? '')
  const user = ref<UserVO | null>(null)

  const isLoggedIn = computed(() => Boolean(token.value))

  async function login(phone: string, password: string) {
    const data = await loginApi({ phone, password })
    token.value = data.token
    user.value = data.user
    localStorage.setItem(TOKEN_KEY, data.token)
  }

  async function fetchMe() {
    if (!token.value) {
      return
    }
    user.value = await meApi()
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem(TOKEN_KEY)
  }

  return { token, user, isLoggedIn, login, fetchMe, logout }
})
