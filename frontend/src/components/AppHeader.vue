<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink, useRouter } from 'vue-router'
import { NAvatar, NDropdown, type DropdownOption } from 'naive-ui'

import { setLocale } from '@/i18n'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const store = useUserStore()
const { t, locale } = useI18n()

onMounted(() => {
  if (store.isLoggedIn && !store.user) {
    store.fetchMe().catch(() => {
      // 令牌失效时由请求层统一处理
    })
  }
})

const menuOptions = computed<DropdownOption[]>(() => [
  { label: t('nav.myOrders'), key: 'orders' },
  { label: t('nav.settings'), key: 'settings' },
  { type: 'divider', key: 'd1' },
  { label: t('nav.logout'), key: 'logout' },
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

function toggleLocale() {
  setLocale(locale.value === 'zh-CN' ? 'en-US' : 'zh-CN')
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
        <span class="text-sm font-semibold text-slate-900">{{ t('app.name') }}</span>
      </RouterLink>

      <div class="flex items-center gap-2">
        <button
          class="rounded-lg px-2 py-1 text-xs text-slate-500 transition hover:bg-slate-100 hover:text-slate-900"
          :title="t('nav.language')"
          @click="toggleLocale"
        >
          {{ locale === 'zh-CN' ? 'EN' : '中文' }}
        </button>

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
            {{ t('nav.login') }}
          </RouterLink>
          <RouterLink
            to="/register"
            class="rounded-lg bg-brand-600 px-3.5 py-1.5 text-sm text-white transition hover:bg-brand-700"
          >
            {{ t('nav.register') }}
          </RouterLink>
        </nav>
      </div>
    </div>
  </header>
</template>
