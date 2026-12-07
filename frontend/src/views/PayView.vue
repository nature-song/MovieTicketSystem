<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { NButton, NSkeleton, useMessage } from 'naive-ui'

import { getOrder } from '@/api/order'
import { payOrder } from '@/api/payment'
import AppHeader from '@/components/AppHeader.vue'
import type { OrderVO } from '@/types/api'

const route = useRoute()
const router = useRouter()
const message = useMessage()

const order = ref<OrderVO | null>(null)
const loading = ref(true)
const paying = ref(false)
const channel = ref(1)

const CHANNELS = [
  { value: 1, name: '模拟支付', desc: '演示环境，不产生真实扣款' },
  { value: 2, name: '支付宝', desc: '跳转支付宝完成付款' },
  { value: 3, name: '微信支付', desc: '扫码完成付款' },
]

onMounted(async () => {
  try {
    order.value = await getOrder(route.params.id as string)
    if (order.value.status !== 0) {
      message.info('该订单无需支付')
      await router.replace(`/orders/${order.value.id}`)
    }
  } catch {
    order.value = null
  } finally {
    loading.value = false
  }
})

/** 剩余支付时间，按秒刷新 */
const remainText = ref('')
const remainSeconds = ref(0)
let timer = 0

function tick() {
  if (!order.value) {
    return
  }
  const end = new Date(order.value.expireTime.replace(' ', 'T')).getTime()
  const diff = Math.max(0, Math.floor((end - Date.now()) / 1000))
  remainSeconds.value = diff
  const m = String(Math.floor(diff / 60)).padStart(2, '0')
  const s = String(diff % 60).padStart(2, '0')
  remainText.value = `${m}:${s}`
  if (diff <= 0) {
    window.clearInterval(timer)
    message.warning('订单已超时，请重新下单')
  }
}

onMounted(() => {
  timer = window.setInterval(tick, 1000)
  tick()
})

onUnmounted(() => window.clearInterval(timer))

const seatText = computed(() =>
  order.value ? order.value.seats.map((s) => `${s.rowNo}排${s.colNo}座`).join('、') : '',
)

async function handlePay() {
  if (!order.value) {
    return
  }
  paying.value = true
  try {
    const paid = await payOrder({ orderId: order.value.id, channel: channel.value })
    message.success('支付成功')
    await router.replace(`/orders/${paid.id}`)
  } catch {
    // 错误由请求层提示
  } finally {
    paying.value = false
  }
}
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <AppHeader />

    <main class="mx-auto max-w-lg px-6 py-8">
      <h1 class="text-lg font-semibold text-slate-900">收银台</h1>

      <div v-if="loading" class="mt-6 space-y-3">
        <n-skeleton height="140px" :sharp="false" />
        <n-skeleton height="180px" :sharp="false" />
      </div>

      <div v-else-if="!order" class="mt-20 text-center text-sm text-slate-400">
        订单不存在
      </div>

      <template v-else>
        <!-- 订单摘要 -->
        <section class="mt-5 rounded-xl border border-slate-200 bg-white p-5">
          <p class="text-sm font-medium text-slate-900">{{ order.movieTitle }}</p>
          <p class="mt-1 text-xs text-slate-500">
            {{ order.cinemaName }} · {{ order.hallName }}
          </p>
          <p class="mt-0.5 text-xs text-slate-500">
            {{ order.showDate }} {{ order.startTime.slice(11, 16) }} 开场
          </p>
          <p class="mt-2 text-xs text-slate-500">座位：{{ seatText }}</p>
          <p class="mt-1 text-xs text-slate-400">订单号 {{ order.orderNo }}</p>
        </section>

        <!-- 金额 -->
        <section class="mt-4 rounded-xl border border-slate-200 bg-white px-5 py-6 text-center">
          <p class="text-xs text-slate-400">应付金额</p>
          <p class="mt-1 text-3xl font-semibold text-slate-900">¥{{ order.payAmount }}</p>
          <p v-if="remainSeconds > 0" class="mt-2 text-xs text-amber-600">
            剩余支付时间 {{ remainText }}
          </p>
          <p v-else class="mt-2 text-xs text-red-500">订单已超时</p>
        </section>

        <!-- 支付方式 -->
        <section class="mt-6">
          <h2 class="text-sm font-medium text-slate-500">选择支付方式</h2>
          <div class="mt-3 space-y-2">
            <button
              v-for="c in CHANNELS"
              :key="c.value"
              type="button"
              class="flex w-full items-center justify-between rounded-xl border px-4 py-3 text-left transition"
              :class="
                channel === c.value
                  ? 'border-brand-600 bg-brand-50'
                  : 'border-slate-200 bg-white hover:border-slate-300'
              "
              @click="channel = c.value"
            >
              <div>
                <p class="text-sm font-medium text-slate-900">{{ c.name }}</p>
                <p class="mt-0.5 text-xs text-slate-400">{{ c.desc }}</p>
              </div>
              <span
                class="flex h-4 w-4 items-center justify-center rounded-full border"
                :class="
                  channel === c.value ? 'border-brand-600' : 'border-slate-300'
                "
              >
                <span
                  v-if="channel === c.value"
                  class="h-2 w-2 rounded-full bg-brand-600"
                ></span>
              </span>
            </button>
          </div>
        </section>

        <div class="mt-8">
          <n-button
            type="primary"
            size="large"
            block
            :loading="paying"
            :disabled="remainSeconds <= 0"
            @click="handlePay"
          >
            确认支付 ¥{{ order.payAmount }}
          </n-button>
        </div>

        <RouterLink
          :to="`/orders/${order.id}`"
          class="mt-4 block text-center text-xs text-slate-400 hover:text-slate-600"
        >
          暂不支付，返回订单
        </RouterLink>
      </template>
    </main>
  </div>
</template>
