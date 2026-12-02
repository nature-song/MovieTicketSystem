<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { NSpin } from 'naive-ui'

import { useUserStore } from '@/stores/user'

const router = useRouter()
const store = useUserStore()
const loading = ref(true)

onMounted(async () => {
  try {
    await store.fetchMe()
  } catch {
    // 失败时保留页面，错误已由请求层提示
  } finally {
    loading.value = false
  }
})

async function handleLogout() {
  store.logout()
  await router.replace({ name: 'login' })
}
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <header class="border-b border-slate-200 bg-white">
      <div class="mx-auto flex h-14 max-w-4xl items-center justify-between px-6">
        <div class="flex items-center gap-2.5">
          <div
            class="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600 text-sm font-semibold text-white"
          >
            影
          </div>
          <span class="text-sm font-semibold text-slate-900">星轶影城</span>
        </div>

        <div class="flex items-center gap-4">
          <span class="text-sm text-slate-600">{{ store.user?.nickname }}</span>
          <button
            class="text-sm text-slate-500 transition hover:text-slate-900"
            @click="handleLogout"
          >
            退出登录
          </button>
        </div>
      </div>
    </header>

    <main class="mx-auto max-w-4xl px-6 py-10">
      <h1 class="text-lg font-semibold text-slate-900">账户信息</h1>

      <div v-if="loading" class="mt-8 flex justify-center py-16">
        <n-spin size="small" />
      </div>

      <div
        v-else-if="store.user"
        class="mt-6 grid grid-cols-1 gap-px overflow-hidden rounded-xl border border-slate-200 bg-slate-200 sm:grid-cols-2"
      >
        <div class="bg-white px-5 py-4">
          <p class="text-xs text-slate-400">昵称</p>
          <p class="mt-1 text-sm text-slate-900">{{ store.user.nickname }}</p>
        </div>
        <div class="bg-white px-5 py-4">
          <p class="text-xs text-slate-400">手机号</p>
          <p class="mt-1 text-sm text-slate-900">{{ store.user.phone }}</p>
        </div>
        <div class="bg-white px-5 py-4">
          <p class="text-xs text-slate-400">会员等级</p>
          <p class="mt-1 text-sm text-slate-900">{{ store.user.levelName }}</p>
        </div>
        <div class="bg-white px-5 py-4">
          <p class="text-xs text-slate-400">购票折扣</p>
          <p class="mt-1 text-sm text-slate-900">
            {{ (store.user.discountRate * 10).toFixed(1) }} 折
          </p>
        </div>
        <div class="bg-white px-5 py-4">
          <p class="text-xs text-slate-400">可用积分</p>
          <p class="mt-1 text-sm text-slate-900">{{ store.user.points }}</p>
        </div>
        <div class="bg-white px-5 py-4">
          <p class="text-xs text-slate-400">累计消费</p>
          <p class="mt-1 text-sm text-slate-900">¥ {{ store.user.totalConsume }}</p>
        </div>
      </div>
    </main>
  </div>
</template>
