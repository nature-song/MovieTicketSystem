<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { NButton, NSkeleton } from 'naive-ui'

import { getOrder } from '@/api/order'
import AppHeader from '@/components/AppHeader.vue'
import type { OrderVO } from '@/types/api'

const route = useRoute()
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

const STATUS: Record<number, { text: string; cls: string }> = {
  0: { text: '待支付', cls: 'bg-amber-50 text-amber-600' },
  1: { text: '已支付', cls: 'bg-emerald-50 text-emerald-600' },
  2: { text: '已完成', cls: 'bg-slate-100 text-slate-600' },
  3: { text: '已取消', cls: 'bg-slate-100 text-slate-500' },
  4: { text: '退款中', cls: 'bg-orange-50 text-orange-600' },
  5: { text: '已退款', cls: 'bg-slate-100 text-slate-500' },
}

const statusInfo = computed(() =>
  order.value ? (STATUS[order.value.status] ?? { text: '未知', cls: 'bg-slate-100' }) : null,
)

function dt(t: string | null) {
  return t ? t.replace('T', ' ').slice(0, 16) : '-'
}

function seatText(rowNo: number, colNo: number) {
  return `${rowNo} 排 ${colNo} 座`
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
        订单不存在
      </div>

      <template v-else>
        <div class="flex items-center justify-between">
          <h1 class="text-lg font-semibold text-slate-900">订单详情</h1>
          <span
            v-if="statusInfo"
            class="rounded-full px-3 py-1 text-xs font-medium"
            :class="statusInfo.cls"
          >
            {{ statusInfo.text }}
          </span>
        </div>

        <section class="mt-6 rounded-xl border border-slate-200 bg-white p-6">
          <h2 class="text-base font-semibold text-slate-900">{{ order.movieTitle }}</h2>
          <p class="mt-1 text-sm text-slate-500">
            {{ order.cinemaName }} · {{ order.hallName }}
          </p>
          <p class="mt-1 text-sm text-slate-500">
            {{ order.showDate }} {{ order.startTime.slice(11, 16) }} 开场
          </p>
          <p class="mt-3 text-sm text-slate-700">
            座位：{{ order.seats.map((s) => seatText(s.rowNo, s.colNo)).join('、') }}
          </p>
        </section>

        <section class="mt-4 rounded-xl border border-slate-200 bg-white p-6">
          <dl class="grid grid-cols-[88px_1fr] gap-y-2.5 text-sm">
            <dt class="text-slate-400">订单号</dt>
            <dd class="text-slate-700">{{ order.orderNo }}</dd>

            <dt class="text-slate-400">取票码</dt>
            <dd class="text-slate-700 tracking-wider">{{ order.pickupCode || '-' }}</dd>

            <dt class="text-slate-400">票数</dt>
            <dd class="text-slate-700">{{ order.ticketCount }} 张</dd>

            <dt class="text-slate-400">票面总价</dt>
            <dd class="text-slate-700">¥{{ order.totalAmount }}</dd>

            <dt class="text-slate-400">会员优惠</dt>
            <dd class="text-slate-700">- ¥{{ order.discountAmount }}</dd>

            <dt class="text-slate-400">应付金额</dt>
            <dd class="text-base font-semibold text-slate-900">¥{{ order.payAmount }}</dd>

            <dt class="text-slate-400">下单时间</dt>
            <dd class="text-slate-700">{{ dt(order.createdAt) }}</dd>

            <template v-if="order.payTime">
              <dt class="text-slate-400">支付时间</dt>
              <dd class="text-slate-700">{{ dt(order.payTime) }}</dd>
            </template>
          </dl>

          <p
            v-if="order.status === 0"
            class="mt-4 border-t border-slate-100 pt-3 text-xs text-amber-600"
          >
            请在 {{ dt(order.expireTime) }} 前完成支付，超时订单将自动取消并释放座位
          </p>
        </section>

        <div v-if="order.status === 0" class="mt-6">
          <RouterLink :to="`/orders/${order.id}/pay`">
            <n-button type="primary" size="large" block>立即支付 ¥{{ order.payAmount }}</n-button>
          </RouterLink>
        </div>

        <div class="mt-6 flex gap-4 text-sm">
          <RouterLink to="/orders" class="text-brand-600 hover:underline">我的订单</RouterLink>
          <RouterLink to="/" class="text-slate-500 hover:text-slate-900">继续浏览影片</RouterLink>
        </div>
      </template>
    </main>
  </div>
</template>
