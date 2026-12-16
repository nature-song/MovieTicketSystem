<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useAdminStore } from '@/stores/admin'

const router = useRouter()
const route = useRoute()
const store = useAdminStore()

onMounted(() => {
  if (store.isLoggedIn && !store.admin) {
    store.fetchMe().catch(() => {
      // 令牌失效由请求层处理
    })
  }
})

const MENUS: { label: string; path: string; superOnly?: boolean }[] = [
  { label: '概览', path: '/admin' },
  { label: '影片管理', path: '/admin/movies' },
  { label: '影院管理', path: '/admin/cinemas' },
  { label: '影厅管理', path: '/admin/halls' },
  { label: '排片管理', path: '/admin/schedules' },
  { label: '订单管理', path: '/admin/orders' },
  { label: '退票审核', path: '/admin/refunds' },
  { label: '卖品管理', path: '/admin/concessions' },
  { label: '优惠券管理', path: '/admin/coupons', superOnly: true },
  { label: '操作日志', path: '/admin/logs' },
  { label: '数据统计', path: '/admin/stats' },
  { label: '用户管理', path: '/admin/users' },
  { label: '评论管理', path: '/admin/comments' },
  { label: '管理员账号', path: '/admin/accounts', superOnly: true },
]

const menus = computed(() => MENUS.filter((m) => !m.superOnly || store.admin?.role === 2))

const pageTitle = computed(() => (route.meta.title as string | undefined) ?? '管理后台')

const scopeText = computed(() => {
  if (!store.admin) {
    return ''
  }
  return store.admin.role === 2 ? '全部影院' : (store.admin.cinemaName ?? '')
})

function handleLogout() {
  store.logout()
  router.replace('/admin/login')
}
</script>

<template>
  <div class="flex min-h-screen bg-slate-100">
    <!-- 侧边栏 -->
    <aside class="flex w-56 shrink-0 flex-col bg-slate-900">
      <div class="flex h-14 items-center gap-2.5 border-b border-white/10 px-5">
        <img src="/logo.jpg" alt="欣欣影院" class="h-8 w-8 rounded-lg object-cover" />
        <span class="text-sm font-semibold text-white">管理后台</span>
      </div>

      <nav class="flex-1 space-y-0.5 p-3">
        <RouterLink
          v-for="m in menus"
          :key="m.path"
          :to="m.path"
          class="block rounded-lg px-3 py-2 text-sm text-slate-300 transition hover:bg-white/10 hover:text-white"
          active-class="bg-brand-600 text-white hover:bg-brand-600"
          :exact-active-class="m.path === '/admin' ? 'bg-brand-600 text-white hover:bg-brand-600' : ''"
        >
          {{ m.label }}
        </RouterLink>
      </nav>

      <div class="border-t border-white/10 p-3">
        <RouterLink to="/" class="block rounded-lg px-3 py-2 text-xs text-slate-400 hover:text-white">
          ← 返回观影首页
        </RouterLink>
      </div>
    </aside>

    <!-- 主区域 -->
    <div class="flex min-w-0 flex-1 flex-col">
      <header
        class="flex h-14 shrink-0 items-center justify-between border-b border-slate-200 bg-white px-6"
      >
        <h1 class="text-sm font-medium text-slate-900">{{ pageTitle }}</h1>

        <div class="flex items-center gap-3">
          <div class="text-right">
            <p class="text-sm text-slate-900">{{ store.admin?.realName }}</p>
            <p class="text-xs text-slate-400">{{ scopeText }}</p>
          </div>
          <button
            class="text-xs text-slate-500 transition hover:text-slate-900"
            @click="handleLogout"
          >
            退出
          </button>
        </div>
      </header>

      <main class="flex-1 p-6">
        <router-view />
      </main>
    </div>
  </div>
</template>
