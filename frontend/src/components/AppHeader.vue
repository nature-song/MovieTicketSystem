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
  { label: t('nav.coupons'), key: 'coupons' },
  { label: t('nav.settings'), key: 'settings' },
  { type: 'divider', key: 'd1' },
  { label: t('nav.logout'), key: 'logout' },
])

async function handleSelect(key: string) {
  if (key === 'orders') {
    await router.push('/orders')
  } else if (key === 'coupons') {
    await router.push('/coupons')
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
  <header class="sticky top-0 z-30 bg-ink-900/95 backdrop-blur">
    <div class="mx-auto flex h-16 max-w-6xl items-center gap-6 px-6">
      <!-- 品牌 -->
      <RouterLink to="/" class="flex shrink-0 items-center gap-2.5">
        <span
          class="flex h-9 w-9 items-center justify-center rounded-lg bg-accent-500 text-base font-bold text-white shadow-[0_2px_10px_rgba(255,95,22,0.45)]"
        >
          影
        </span>
        <span class="text-[15px] font-semibold tracking-wide text-white">{{ t('app.name') }}</span>
      </RouterLink>

      <!-- 城市 -->
      <div class="hidden items-center gap-1 text-sm text-white/60 sm:flex">
        <svg class="h-3.5 w-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M12 21s7-5.6 7-11a7 7 0 1 0-14 0c0 5.4 7 11 7 11Z" />
          <circle cx="12" cy="10" r="2.6" />
        </svg>
        <span class="text-white/85">杭州</span>
      </div>

      <!-- 主导航 -->
      <nav class="hidden items-center gap-5 text-sm md:flex">
        <RouterLink to="/" class="text-white/90 transition hover:text-accent-400">
          {{ t('nav.movies') }}
        </RouterLink>
        <RouterLink
          v-if="store.user"
          to="/orders"
          class="text-white/60 transition hover:text-accent-400"
        >
          {{ t('nav.myOrders') }}
        </RouterLink>
      </nav>

      <div class="flex-1"></div>

      <div class="flex items-center gap-3">
        <button
          class="rounded-md px-2 py-1 text-xs text-white/50 transition hover:bg-white/10 hover:text-white"
          :title="t('nav.language')"
          @click="toggleLocale"
        >
          {{ locale === 'zh-CN' ? 'EN' : '中文' }}
        </button>

        <nav v-if="store.user" class="flex items-center gap-1">
          <n-dropdown trigger="click" :options="menuOptions" @select="handleSelect">
            <button
              class="flex items-center gap-2 rounded-full py-1 pl-1 pr-3 transition hover:bg-white/10"
            >
              <n-avatar
                round
                :size="28"
                :src="store.user.avatar ?? undefined"
                class="bg-accent-500/20 text-accent-400"
              >
                {{ store.user.nickname.slice(0, 1) }}
              </n-avatar>
              <span class="text-sm text-white/85">{{ store.user.nickname }}</span>
            </button>
          </n-dropdown>
        </nav>

        <nav v-else class="flex items-center gap-3">
          <RouterLink to="/login" class="text-sm text-white/70 transition hover:text-white">
            {{ t('nav.login') }}
          </RouterLink>
          <RouterLink
            to="/register"
            class="rounded-full bg-accent-500 px-4 py-1.5 text-sm font-medium text-white transition hover:bg-accent-600"
          >
            {{ t('nav.register') }}
          </RouterLink>
        </nav>
      </div>
    </div>
  </header>
</template>
