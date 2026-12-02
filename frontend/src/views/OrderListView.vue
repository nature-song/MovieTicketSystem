<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { NSkeleton } from 'naive-ui'

import { getOrderCounts, listOrders } from '@/api/order'
import AppHeader from '@/components/AppHeader.vue'
import { ORDER_STATUS, type OrderListItemVO, type OrderStatusCountVO } from '@/types/api'

const route = useRoute()
const router = useRouter()

const TABS: { label: string; status?: number }[] = [
  { label: '全部' },
  { label: '待支付', status: 0 },
  { label: '已支付', status: 1 },
  { label: '已完成', status: 2 },
  { label: '已取消', status: 3 },
  { label: '退款中', status: 4 },
]

const activeStatus = ref<number | undefined>(
  route.query.status !== undefined ? Number(route.query.status) : undefined,
)
const orders = ref<OrderListItemVO[]>([])
const counts = ref<OrderStatusCountVO[]>([])
const loading = ref(true)

const STATUS_STYLE: Record<number, string> = {
  0: 'bg-amber-50 text-amber-600',
  1: 'bg-emerald-50 text-emerald-600',
  2: 'bg-slate-100 text-slate-600',
  3: 'bg-slate-100 text-slate-500',
  4: 'bg-orange-50 text-orange-600',
  5: 'bg-slate-100 text-slate-500',
}

function countOf(status?: number) {
  if (status === undefined) {
    return counts.value.reduce((sum, c) => sum + c.total, 0)
  }
  return counts.value.find((c) => c.status === status)?.total ?? 0
}

async function load() {
  loading.value = true
  try {
    const data = await listOrders({ status: activeStatus.value, page: 1, size: 50 })
    orders.value = data.records
  } catch {
    orders.value = []
  } finally {
    loading.value = false
  }
}

async function loadCounts() {
  try {
    counts.value = await getOrderCounts()
  } catch {
    counts.value = []
  }
}

onMounted(async () => {
  await Promise.all([load(), loadCounts()])
})

async function switchTab(status?: number) {
  activeStatus.value = status
  const query = status === undefined ? {} : { status: String(status) }
  await router.replace({ path: '/orders', query })
  await load()
}

function dt(t: string) {
  return t.replace('T', ' ').slice(5, 16)
}
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <AppHeader />

    <main class="mx-auto max-w-3xl px-6 py-8">
      <h1 class="text-lg font-semibold text-slate-900">我的订单</h1>

      <div class="mt-4 flex gap-1 overflow-x-auto border-b border-slate-200 pb-px">
        <button
          v-for="t in TABS"
          :key="t.label"
          class="shrink-0 border-b-2 px-3 py-2 text-sm transition"
          :class="
            activeStatus === t.status
              ? 'border-brand-600 font-medium text-brand-600'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          "
          @click="switchTab(t.status)"
        >
          {{ t.label }}
          <span v-if="countOf(t.status) > 0" class="ml-1 text-xs text-slate-400">
            {{ countOf(t.status) }}
          </span>
        </button>
      </div>

      <div v-if="loading" class="mt-6 space-y-3">
        <n-skeleton v-for="i in 3" :key="i" height="96px" :sharp="false" />
      </div>

      <div v-else-if="orders.length === 0" class="mt-24 text-center">
        <p class="text-sm text-slate-400">暂无订单</p>
        <RouterLink to="/" class="mt-3 inline-block text-sm text-brand-600 hover:underline">
          去看看正在热映的影片
        </RouterLink>
      </div>

      <div v-else class="mt-4 space-y-3">
        <RouterLink
          v-for="o in orders"
          :key="o.id"
          :to="`/orders/${o.id}`"
          class="flex gap-4 rounded-xl border border-slate-200 bg-white p-4 transition hover:shadow-sm"
        >
          <div class="h-[72px] w-[52px] shrink-0 overflow-hidden rounded-lg bg-slate-100">
            <img
              v-if="o.poster"
              :src="o.poster"
              :alt="o.movieTitle"
              class="h-full w-full object-cover"
            />
            <div
              v-else
              class="flex h-full items-center justify-center text-xl font-semibold text-slate-300"
            >
              {{ o.movieTitle.slice(0, 1) }}
            </div>
          </div>

          <div class="min-w-0 flex-1">
            <div class="flex items-start justify-between gap-3">
              <p class="truncate text-sm font-medium text-slate-900">{{ o.movieTitle }}</p>
              <span
                class="shrink-0 rounded-full px-2 py-0.5 text-xs"
                :class="STATUS_STYLE[o.status] ?? 'bg-slate-100 text-slate-500'"
              >
                {{ ORDER_STATUS[o.status] ?? '未知' }}
              </span>
            </div>

            <p class="mt-1 truncate text-xs text-slate-500">
              {{ o.cinemaName }} · {{ o.hallName }}
            </p>
            <p class="mt-0.5 text-xs text-slate-500">
              {{ dt(o.startTime) }} · {{ o.ticketCount }} 张
            </p>

            <div class="mt-1.5 flex items-center justify-between">
              <span class="text-xs text-slate-400">订单号 {{ o.orderNo }}</span>
              <span class="text-sm font-medium text-slate-900">¥{{ o.payAmount }}</span>
            </div>
          </div>
        </RouterLink>
      </div>
    </main>
  </div>
</template>
