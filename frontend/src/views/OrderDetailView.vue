<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink, useRoute } from 'vue-router'
import { NButton, NSkeleton, useMessage } from 'naive-ui'

import { applyRefund, getOrder } from '@/api/order'
import AppHeader from '@/components/AppHeader.vue'
import QrCode from '@/components/QrCode.vue'
import type { OrderVO } from '@/types/api'

const route = useRoute()
const message = useMessage()
const { t } = useI18n()

const order = ref<OrderVO | null>(null)
const loading = ref(true)

onMounted(async () => {
  try {
    order.value = await getOrder(route.params.id as string)
  } catch {
    order.value = null
  } finally {
    loading.value = false
  }
})

const STATUS_STYLE: Record<number, string> = {
  0: 'bg-amber-50 text-amber-600',
  1: 'bg-emerald-50 text-emerald-600',
  2: 'bg-slate-100 text-slate-600',
  3: 'bg-slate-100 text-slate-500',
  4: 'bg-orange-50 text-orange-600',
  5: 'bg-slate-100 text-slate-500',
}

const statusCls = computed(() =>
  order.value ? (STATUS_STYLE[order.value.status] ?? 'bg-slate-100') : '',
)

async function handleRefund() {
  if (!order.value) {
    return
  }
  try {
    await applyRefund(order.value.id, '用户申请退票')
    message.success('退票申请已提交，等待影院审核')
    order.value = await getOrder(order.value.id)
  } catch {
    // 错误由请求层提示
  }
}

function dt(value: string | null) {
  return value ? value.replace('T', ' ').slice(0, 16) : '-'
}

function seatText(rowNo: number, colNo: number) {
  return t('seat.seatLabel', { row: rowNo, col: colNo })
}
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <AppHeader />

    <main class="mx-auto max-w-3xl px-6 py-8">
      <div v-if="loading" class="mt-8 space-y-3">
        <n-skeleton text width="30%" />
        <n-skeleton height="200px" :sharp="false" />
      </div>

      <div v-else-if="!order" class="mt-20 text-center text-sm text-slate-400">
        {{ t('orderDetail.notFound') }}
      </div>

      <template v-else>
        <div class="flex items-center justify-between">
          <h1 class="text-lg font-semibold text-slate-900">{{ t('orderDetail.title') }}</h1>
          <span class="rounded-full px-3 py-1 text-xs font-medium" :class="statusCls">
            {{ t(`status.${order.status}`) }}
          </span>
        </div>

        <section class="mt-6 rounded-xl border border-slate-200 bg-white p-6">
          <h2 class="text-base font-semibold text-slate-900">{{ order.movieTitle }}</h2>
          <p class="mt-1 text-sm text-slate-500">
            {{ order.cinemaName }} · {{ order.hallName }}
          </p>
          <p class="mt-1 text-sm text-slate-500">
            {{ order.showDate }} {{ order.startTime.slice(11, 16) }}
          </p>
          <p class="mt-3 text-sm text-slate-700">
            {{ t('orderDetail.seats') }}：{{
              order.seats.map((s) => seatText(s.rowNo, s.colNo)).join('、')
            }}
          </p>
        </section>

        <section class="mt-4 rounded-xl border border-slate-200 bg-white p-6">
          <dl class="grid grid-cols-[110px_1fr] gap-y-2.5 text-sm">
            <dt class="text-slate-400">{{ t('orderDetail.orderNo') }}</dt>
            <dd class="text-slate-700">{{ order.orderNo }}</dd>

            <dt class="text-slate-400">{{ t('orderDetail.pickupCode') }}</dt>
            <dd class="tracking-wider text-slate-700">{{ order.pickupCode || '-' }}
        <div v-if="order.pickupCode" class="mt-2">
          <QrCode :value="order.pickupCode" :size="120" />
        </div></dd>

            <dt class="text-slate-400">{{ t('orderDetail.ticketCount') }}</dt>
            <dd class="text-slate-700">{{ t('orderDetail.tickets', { n: order.ticketCount }) }}</dd>

            <dt class="text-slate-400">{{ t('orderDetail.totalAmount') }}</dt>
            <dd class="text-slate-700">¥{{ order.totalAmount }}</dd>

            <dt class="text-slate-400">{{ t('orderDetail.memberDiscount') }}</dt>
            <dd class="text-slate-700">- ¥{{ order.discountAmount }}</dd>

            <dt class="text-slate-400">{{ t('orderDetail.payable') }}</dt>
            <dd class="text-base font-semibold text-slate-900">¥{{ order.payAmount }}</dd>

            <dt class="text-slate-400">{{ t('orderDetail.createdAt') }}</dt>
            <dd class="text-slate-700">{{ dt(order.createdAt) }}</dd>

            <template v-if="order.payTime">
              <dt class="text-slate-400">{{ t('orderDetail.paidAt') }}</dt>
              <dd class="text-slate-700">{{ dt(order.payTime) }}</dd>
            </template>
          </dl>

          <p
            v-if="order.status === 0"
            class="mt-4 border-t border-slate-100 pt-3 text-xs text-amber-600"
          >
            {{ t('orderDetail.payDeadline', { time: dt(order.expireTime) }) }}
          </p>
        </section>

        <div v-if="order.status === 0" class="mt-6">
          <RouterLink :to="`/orders/${order.id}/pay`">
            <n-button type="primary" size="large" block>
              {{ t('orderDetail.payNow', { price: `¥${order.payAmount}` }) }}
            </n-button>
          </RouterLink>
        </div>

        <div v-if="order.status === 1" class="mt-6">
          <n-button secondary type="warning" block @click="handleRefund">
            申请退票（开场前 30 分钟可申请，每月限 3 次）
          </n-button>
        </div>

        <div class="mt-6 flex gap-4 text-sm">
          <RouterLink to="/orders" class="text-brand-600 hover:underline">
            {{ t('orderDetail.myOrders') }}
          </RouterLink>
          <RouterLink to="/" class="text-slate-500 hover:text-slate-900">
            {{ t('orderDetail.continueBrowse') }}
          </RouterLink>
        </div>
      </template>
    </main>
  </div>
</template>
