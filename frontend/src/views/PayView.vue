<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'
import { NButton, NSkeleton, useMessage } from 'naive-ui'

import { getOrder } from '@/api/order'
import { payOrder } from '@/api/payment'
import AppHeader from '@/components/AppHeader.vue'
import type { OrderVO } from '@/types/api'

const route = useRoute()
const router = useRouter()
const message = useMessage()
const { t } = useI18n()

const order = ref<OrderVO | null>(null)
const loading = ref(true)
const paying = ref(false)
const channel = ref(1)

const CHANNELS = computed(() => [
  { value: 1, name: t('channels.mock'), desc: t('channelDesc.mock') },
  { value: 2, name: t('channels.alipay'), desc: t('channelDesc.alipay') },
  { value: 3, name: t('channels.wechat'), desc: t('channelDesc.wechat') },
])

onMounted(async () => {
  try {
    order.value = await getOrder(route.params.id as string)
    if (order.value.status !== 0) {
      message.info(t('pay.notPayable'))
      await router.replace(`/orders/${order.value.id}`)
    }
  } catch {
    order.value = null
  } finally {
    loading.value = false
  }
})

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
  }
}

onMounted(() => {
  timer = window.setInterval(tick, 1000)
  tick()
})

onUnmounted(() => window.clearInterval(timer))

const seatText = computed(() =>
  order.value ? order.value.seats.map((s) => `${s.rowNo}-${s.colNo}`).join(', ') : '',
)

async function handlePay() {
  if (!order.value) {
    return
  }
  paying.value = true
  try {
    const paid = await payOrder({ orderId: order.value.id, channel: channel.value })
    message.success(t('pay.success'))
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
      <h1 class="text-lg font-semibold text-slate-900">{{ t('pay.title') }}</h1>

      <div v-if="loading" class="mt-6 space-y-3">
        <n-skeleton height="140px" :sharp="false" />
        <n-skeleton height="180px" :sharp="false" />
      </div>

      <div v-else-if="!order" class="mt-20 text-center text-sm text-slate-400">
        {{ t('pay.notFound') }}
      </div>

      <template v-else>
        <section class="mt-5 rounded-xl border border-slate-200 bg-white p-5">
          <p class="text-sm font-medium text-slate-900">{{ order.movieTitle }}</p>
          <p class="mt-1 text-xs text-slate-500">
            {{ order.cinemaName }} · {{ order.hallName }}
          </p>
          <p class="mt-0.5 text-xs text-slate-500">
            {{ order.showDate }} {{ order.startTime.slice(11, 16) }}
          </p>
          <p class="mt-2 text-xs text-slate-500">{{ t('orderDetail.seats') }}：{{ seatText }}</p>
          <p class="mt-1 text-xs text-slate-400">
            {{ t('orderDetail.orderNo') }} {{ order.orderNo }}
          </p>
        </section>

        <section class="mt-4 rounded-xl border border-slate-200 bg-white px-5 py-6 text-center">
          <p class="text-xs text-slate-400">{{ t('pay.payable') }}</p>
          <p class="mt-1 text-3xl font-semibold text-slate-900">¥{{ order.payAmount }}</p>
          <p v-if="remainSeconds > 0" class="mt-2 text-xs text-amber-600">
            {{ t('pay.remaining', { time: remainText }) }}
          </p>
          <p v-else class="mt-2 text-xs text-red-500">{{ t('pay.expired') }}</p>
        </section>

        <section class="mt-6">
          <h2 class="text-sm font-medium text-slate-500">{{ t('pay.chooseChannel') }}</h2>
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
                :class="channel === c.value ? 'border-brand-600' : 'border-slate-300'"
              >
                <span v-if="channel === c.value" class="h-2 w-2 rounded-full bg-brand-600"></span>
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
            {{ t('pay.confirm', { price: `¥${order.payAmount}` }) }}
          </n-button>
        </div>

        <RouterLink
          :to="`/orders/${order.id}`"
          class="mt-4 block text-center text-xs text-slate-400 hover:text-slate-600"
        >
          {{ t('pay.backToOrder') }}
        </RouterLink>
      </template>
    </main>
  </div>
</template>
