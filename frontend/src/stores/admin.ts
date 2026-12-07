import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { adminLoginApi, adminMeApi } from '@/api/admin/auth'
import type { AdminVO } from '@/types/api'
import { ADMIN_TOKEN_KEY } from '@/utils/adminRequest'

export const useAdminStore = defineStore('admin', () => {
  const token = ref<string>(localStorage.getItem(ADMIN_TOKEN_KEY) ?? '')
  const admin = ref<AdminVO | null>(null)

  const isLoggedIn = computed(() => Boolean(token.value))
  const isSuperAdmin = computed(() => admin.value?.role === 2)

  async function login(username: string, password: string) {
    const data = await adminLoginApi({ username, password })
    token.value = data.token
    admin.value = data.admin
    localStorage.setItem(ADMIN_TOKEN_KEY, data.token)
  }

  async function fetchMe() {
    if (!token.value) {
      return
    }
    admin.value = await adminMeApi()
  }

  function logout() {
    token.value = ''
    admin.value = null
    localStorage.removeItem(ADMIN_TOKEN_KEY)
  }

  return { token, admin, isLoggedIn, isSuperAdmin, login, fetchMe, logout }
})
