<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { NAvatar, NDropdown, type DropdownOption } from 'naive-ui'

import { useUserStore } from '@/stores/user'

const router = useRouter()
const store = useUserStore()

onMounted(() => {
  if (store.isLoggedIn && !store.user) {
    store.fetchMe().catch(() => {
      // 令牌失效时由请求层统一处理
    })
  }
})

const menuOptions = computed<DropdownOption[]>(() => [
  { label: '我的订单', key: 'orders' },
  { label: '个人设置', key: 'settings' },
  { type: 'divider', key: 'd1' },
  { label: '退出登录', key: 'logout' },
])

async function handleSelect(key: string) {
  if (key === 'orders') {
    await router.push('/orders')
  } else if (key === 'settings') {
    await router.push('/settings')
  } else if (key === 'logout') {
    store.logout()
    await router.replace('/')
  }
}
</script>

<template>
  <header class="sticky top-0 z-20 border-b border-slate-200 bg-white/90 backdrop-blur">
    <div class="mx-auto flex h-14 max-w-5xl items-center justify-between px-6">
      <RouterLink to="/" class="flex items-center gap-2.5">
        <span
          class="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600 text-sm font-semibold text-white"
        >
          影
        </span>
        <span class="text-sm font-semibold text-slate-900">星轶影城</span>
      </RouterLink>

      <nav v-if="store.user" class="flex items-center gap-1">
        <n-dropdown trigger="click" :options="menuOptions" @select="handleSelect">
          <button class="flex items-center gap-2 rounded-full py-1 pl-1 pr-3 hover:bg-slate-100">
            <n-avatar
              round
              :size="28"
              :src="store.user.avatar ?? undefined"
              class="bg-brand-100 text-brand-700"
            >
              {{ store.user.nickname.slice(0, 1) }}
            </n-avatar>
            <span class="text-sm text-slate-700">{{ store.user.nickname }}</span>
          </button>
        </n-dropdown>
      </nav>

      <nav v-else class="flex items-center gap-3">
        <RouterLink to="/login" class="text-sm text-slate-600 hover:text-slate-900">
          登录
        </RouterLink>
        <RouterLink
          to="/register"
          class="rounded-lg bg-brand-600 px-3.5 py-1.5 text-sm text-white transition hover:bg-brand-700"
        >
          注册
        </RouterLink>
      </nav>
    </div>
  </header>
</template>
