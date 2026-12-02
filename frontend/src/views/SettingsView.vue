<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { NSpin } from 'naive-ui'

import AppHeader from '@/components/AppHeader.vue'
import { useUserStore } from '@/stores/user'

const store = useUserStore()
const loading = ref(true)

onMounted(async () => {
  try {
    await store.fetchMe()
  } catch {
    // 错误由请求层提示
  } finally {
    loading.value = false
  }
})

const basic = computed(() => [
  { label: '昵称', value: store.user?.nickname ?? '-' },
  { label: '手机号', value: store.user?.phone ?? '-' },
  { label: '用户编号', value: store.user?.userNo ?? '-' },
])

const member = computed(() => [
  { label: '会员等级', value: store.user?.levelName ?? '-' },
  {
    label: '购票折扣',
    value: store.user ? `${(store.user.discountRate * 10).toFixed(1)} 折` : '-',
  },
  { label: '可用积分', value: store.user?.points ?? '-' },
  { label: '累计消费', value: store.user ? `¥ ${store.user.totalConsume}` : '-' },
])
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <AppHeader />

    <main class="mx-auto max-w-3xl px-6 py-8">
      <h1 class="text-lg font-semibold text-slate-900">个人设置</h1>

      <div v-if="loading" class="mt-10 flex justify-center py-16">
        <n-spin size="small" />
      </div>

      <template v-else>
        <section class="mt-6">
          <h2 class="text-sm font-medium text-slate-500">基本资料</h2>
          <div
            class="mt-3 grid grid-cols-1 gap-px overflow-hidden rounded-xl border border-slate-200 bg-slate-200 sm:grid-cols-2"
          >
            <div v-for="it in basic" :key="it.label" class="bg-white px-5 py-4">
              <p class="text-xs text-slate-400">{{ it.label }}</p>
              <p class="mt-1 text-sm text-slate-900">{{ it.value }}</p>
            </div>
            <!-- 条目数为奇数时补一格白底，避免右下角露出容器底色 -->
            <div v-if="basic.length % 2 === 1" class="hidden bg-white sm:block"></div>
          </div>
        </section>

        <section class="mt-8">
          <h2 class="text-sm font-medium text-slate-500">会员信息</h2>
          <div
            class="mt-3 grid grid-cols-1 gap-px overflow-hidden rounded-xl border border-slate-200 bg-slate-200 sm:grid-cols-2"
          >
            <div v-for="it in member" :key="it.label" class="bg-white px-5 py-4">
              <p class="text-xs text-slate-400">{{ it.label }}</p>
              <p class="mt-1 text-sm text-slate-900">{{ it.value }}</p>
            </div>
          </div>
        </section>
      </template>
    </main>
  </div>
</template>
