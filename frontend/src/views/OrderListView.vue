<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { NSkeleton, useMessage } from 'naive-ui'

import { cancelOrder, getOrderCounts, listOrders } from '@/api/order'
import AppHeader from '@/components/AppHeader.vue'
import type { OrderListItemVO, OrderStatusCountVO } from '@/types/api'

const route = useRoute()
const router = useRouter()
const message = useMessage()
const { t } = useI18n()

const TABS = computed<{ label: string; status?: number }[]>(() => [
  { label: t('orders.all') },
  { label: t('status.0'), status: 0 },
  { label: t('status.1'), status: 1 },
  { label: t('status.2'), status: 2 },
  { label: t('status.3'), status: 3 },
  { label: t('status.4'), status: 4 },
])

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

function dt(value: string) {
  return value.replace('T', ' ').slice(5, 16)
}

async function handleCancel(order: OrderListItemVO) {
  try {
    await cancelOrder(order.id)
    message.success(t('orders.cancelSuccess'))
    await Promise.all([load(), loadCounts()])
  } catch {
    // 错误由请求层提示
  }
}
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <AppHeader />

    <main class="mx-auto max-w-3xl px-6 py-8">
      <h1 class="text-lg font-semibold text-slate-900">{{ t('orders.title') }}</h1>

      <div class="mt-4 flex gap-1 overflow-x-auto border-b border-slate-200 pb-px">
        <button
          v-for="tab in TABS"
          :key="tab.label"
          class="shrink-0 border-b-2 px-3 py-2 text-sm transition"
          :class="
            activeStatus === tab.status
              ? 'border-brand-600 font-medium text-brand-600'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          "
          @click="switchTab(tab.status)"
        >
          {{ tab.label }}
          <span v-if="countOf(tab.status) > 0" class="ml-1 text-xs text-slate-400">
            {{ countOf(tab.status) }}
          </span>
        </button>
      </div>

      <div v-if="loading" class="mt-6 space-y-3">
        <n-skeleton v-for="i in 3" :key="i" height="96px" :sharp="false" />
      </div>

      <div v-else-if="orders.length === 0" class="mt-24 text-center">
        <p class="text-sm text-slate-400">{{ t('orders.empty') }}</p>
        <RouterLink to="/" class="mt-3 inline-block text-sm text-brand-600 hover:underline">
          {{ t('orders.emptyHint') }}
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
                {{ t(`status.${o.status}`) }}
              </span>
            </div>

            <p class="mt-1 truncate text-xs text-slate-500">
              {{ o.cinemaName }} · {{ o.hallName }}
            </p>
            <p class="mt-0.5 text-xs text-slate-500">
              {{ dt(o.startTime) }} · {{ o.ticketCount }}
            </p>

            <div class="mt-1.5 flex items-center justify-between">
              <span class="text-xs text-slate-400">{{ t('orders.orderNo') }} {{ o.orderNo }}</span>
              <div class="flex items-center gap-3">
                <button
                  v-if="o.status === 0"
                  class="text-xs text-amber-600 hover:underline"
                  @click.prevent.stop="handleCancel(o)"
                >
                  {{ t('orders.cancel') }}
                </button>
                <span class="text-sm font-medium text-slate-900">¥{{ o.payAmount }}</span>
              </div>
            </div>
          </div>
        </RouterLink>
      </div>
    </main>
  </div>
</template>
