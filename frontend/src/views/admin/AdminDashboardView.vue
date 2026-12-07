<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { NSkeleton } from 'naive-ui'

import { getStatsOverview } from '@/api/admin/stats'
import { useAdminStore } from '@/stores/admin'
import type { StatsOverviewVO } from '@/types/api'

const store = useAdminStore()
const stats = ref<StatsOverviewVO | null>(null)
const loading = ref(true)

onMounted(async () => {
  try {
    stats.value = await getStatsOverview()
  } catch {
    stats.value = null
  } finally {
    loading.value = false
  }
})

const cards = computed(() => [
  { label: '今日票房', value: `¥${stats.value?.todayBoxOffice ?? 0}` },
  { label: '今日订单', value: `${stats.value?.todayOrders ?? 0} 笔` },
  { label: '今日人次', value: `${stats.value?.todayTickets ?? 0} 张` },
  { label: '本月票房', value: `¥${stats.value?.monthBoxOffice ?? 0}` },
])
</script>

<template>
  <div>
    <div v-if="loading" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <n-skeleton v-for="i in 4" :key="i" height="88px" :sharp="false" />
    </div>

    <div v-else class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <div
        v-for="c in cards"
        :key="c.label"
        class="rounded-xl border border-slate-200 bg-white px-5 py-4"
      >
        <p class="text-xs text-slate-400">{{ c.label }}</p>
        <p class="mt-2 text-xl font-semibold text-slate-900">{{ c.value }}</p>
      </div>
    </div>

    <section class="mt-6 rounded-xl border border-slate-200 bg-white p-6">
      <h2 class="text-sm font-medium text-slate-900">当前账号</h2>
      <dl class="mt-4 grid grid-cols-[88px_1fr] gap-y-2 text-sm">
        <dt class="text-slate-400">管理员</dt>
        <dd class="text-slate-700">{{ store.admin?.realName }}</dd>

        <dt class="text-slate-400">账号</dt>
        <dd class="text-slate-700">{{ store.admin?.username }}</dd>

        <dt class="text-slate-400">角色</dt>
        <dd class="text-slate-700">
          {{ store.admin?.role === 2 ? '超级管理员' : '影院管理员' }}
        </dd>

        <dt class="text-slate-400">数据范围</dt>
        <dd class="text-slate-700">
          {{ store.admin?.role === 2 ? '全部影院' : store.admin?.cinemaName }}
        </dd>
      </dl>
    </section>
  </div>
</template>
