<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { NDropdown, NTag, useMessage } from 'naive-ui'

import { useUserStore } from '@/stores/user'

const router = useRouter()
const store = useUserStore()
const message = useMessage()

const loading = ref(true)

onMounted(async () => {
  try {
    await store.fetchMe()
  } catch {
    // 失败时保持页面可用，拦截器已提示
  } finally {
    loading.value = false
  }
})

const menuOptions = [
  { label: '个人中心', key: 'profile' },
  { label: '退出登录', key: 'logout' },
]

async function handleMenu(key: string) {
  if (key === 'logout') {
    store.logout()
    message.success('已退出登录')
    await router.replace({ name: 'login' })
  } else {
    message.info('个人中心将在下一批实现')
  }
}
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <header
      class="sticky top-0 z-20 border-b border-slate-200/70 bg-white/80 backdrop-blur"
    >
      <div class="mx-auto flex h-16 max-w-6xl items-center justify-between px-6">
        <div class="flex items-center gap-3">
          <div
            class="flex h-9 w-9 items-center justify-center rounded-lg bg-brand-600 text-sm font-bold text-white"
          >
            影
          </div>
          <span class="text-base font-semibold text-slate-900">星轶影城</span>
          <n-tag size="small" :bordered="false" type="info" class="ml-1">
            课程设计
          </n-tag>
        </div>

        <n-dropdown
          v-if="store.user"
          trigger="hover"
          :options="menuOptions"
          @select="handleMenu"
        >
          <button class="flex items-center gap-2 rounded-lg px-2 py-1 hover:bg-slate-100">
            <span
              class="flex h-8 w-8 items-center justify-center rounded-full bg-brand-100 text-sm font-medium text-brand-700"
            >
              {{ store.user.nickname.slice(0, 1) }}
            </span>
            <span class="text-sm text-slate-700">{{ store.user.nickname }}</span>
          </button>
        </n-dropdown>
      </div>
    </header>

    <main class="mx-auto max-w-6xl px-6 py-10">
      <div v-if="loading" class="text-sm text-slate-400">正在加载用户信息…</div>

      <template v-else-if="store.user">
        <div class="rounded-2xl bg-gradient-to-r from-brand-600 to-brand-800 p-8 text-white">
          <p class="text-sm text-white/70">欢迎回来</p>
          <h1 class="mt-1 text-2xl font-bold">{{ store.user.nickname }}</h1>
          <div class="mt-6 flex flex-wrap gap-x-10 gap-y-4">
            <div>
              <p class="text-xs text-white/60">会员等级</p>
              <p class="mt-1 text-lg font-medium">{{ store.user.levelName }}</p>
            </div>
            <div>
              <p class="text-xs text-white/60">可用积分</p>
              <p class="mt-1 text-lg font-medium">{{ store.user.points }}</p>
            </div>
            <div>
              <p class="text-xs text-white/60">累计消费</p>
              <p class="mt-1 text-lg font-medium">¥ {{ store.user.totalConsume }}</p>
            </div>
            <div>
              <p class="text-xs text-white/60">购票折扣</p>
              <p class="mt-1 text-lg font-medium">
                {{ (store.user.discountRate * 10).toFixed(1) }} 折
              </p>
            </div>
          </div>
        </div>

        <div class="mt-8 grid gap-6 md:grid-cols-2">
          <div class="rounded-2xl border border-slate-200 bg-white p-6">
            <h2 class="text-base font-semibold text-slate-900">购票入口</h2>
            <p class="mt-2 text-sm leading-relaxed text-slate-500">
              影片浏览、场次选择与在线选座将在第二批实现。当前已完成登录鉴权与用户信息链路。
            </p>
            <div class="mt-5 h-2 w-full overflow-hidden rounded-full bg-slate-100">
              <div class="h-full w-1/4 rounded-full bg-brand-500"></div>
            </div>
            <p class="mt-2 text-xs text-slate-400">第一批 / 共四批</p>
          </div>

          <div class="rounded-2xl border border-slate-200 bg-white p-6">
            <h2 class="text-base font-semibold text-slate-900">接口连通性</h2>
            <ul class="mt-3 space-y-2 text-sm text-slate-600">
              <li class="flex items-center justify-between">
                <span>POST /auth/login</span><span class="text-emerald-600">已连通</span>
              </li>
              <li class="flex items-center justify-between">
                <span>GET /auth/me</span><span class="text-emerald-600">已连通</span>
              </li>
              <li class="flex items-center justify-between">
                <span>Swagger 文档</span>
                <a
                  class="text-brand-600 hover:underline"
                  href="http://localhost:8080/swagger-ui.html"
                  target="_blank"
                  rel="noreferrer"
                >
                  打开
                </a>
              </li>
            </ul>
          </div>
        </div>
      </template>
    </main>
  </div>
</template>
