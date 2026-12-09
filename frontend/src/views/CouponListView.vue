<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { NSkeleton, useMessage } from 'naive-ui'

import {
  claimCoupon,
  listClaimableCoupons,
  listMyCoupons,
  type ClaimableCoupon,
} from '@/api/coupon'
import AppHeader from '@/components/AppHeader.vue'
import type { UserCouponVO } from '@/types/api'

const message = useMessage()

const loading = ref(true)
const active = ref<'usable' | 'used' | 'expired'>('usable')
const coupons = ref<UserCouponVO[]>([])
const claimable = ref<ClaimableCoupon[]>([])
const claimingId = ref<number | null>(null)

const tabs = [
  { key: 'usable', label: '可使用' },
  { key: 'used', label: '已使用' },
  { key: 'expired', label: '已失效' },
] as const

const filtered = computed(() => {
  const now = Date.now()
  return coupons.value.filter((c) => {
    const expired = new Date(c.validEnd).getTime() < now
    if (active.value === 'usable') return c.status === 0 && !expired
    if (active.value === 'used') return c.status === 1
    return c.status === 2 || expired
  })
})

function amountText(c: UserCouponVO) {
  if (c.couponType === 2) {
    return `${(Number(c.discountRate) * 10).toFixed(1)} 折`
  }
  return `¥${Number(c.faceValue).toFixed(0)}`
}

function conditionText(c: UserCouponVO) {
  const parts: string[] = []
  if (Number(c.minAmount) > 0) {
    parts.push(`满 ¥${Number(c.minAmount).toFixed(0)} 可用`)
  } else {
    parts.push('无门槛')
  }
  if (c.scopeType === 1 && c.movieTitle) {
    parts.push(`限《${c.movieTitle}》`)
  } else {
    parts.push('全场通用')
  }
  return parts.join(' · ')
}

function dateText(v: string) {
  return v.slice(0, 10)
}

async function loadAll() {
  loading.value = true
  try {
    const [mine, center] = await Promise.all([listMyCoupons(), listClaimableCoupons()])
    coupons.value = mine
    claimable.value = center
  } catch {
    message.error('优惠券加载失败')
  } finally {
    loading.value = false
  }
}

async function handleClaim(item: ClaimableCoupon) {
  claimingId.value = item.id
  try {
    await claimCoupon(item.id)
    message.success('领取成功，可在「可使用」中查看')
    await loadAll()
  } catch {
    // 错误由请求层提示
  } finally {
    claimingId.value = null
  }
}

function faceText(item: ClaimableCoupon) {
  if (item.couponType === 2) {
    return `${(Number(item.discountRate) * 10).toFixed(1)} 折`
  }
  return `¥${Number(item.faceValue).toFixed(0)}`
}

function conditionTextOf(item: ClaimableCoupon) {
  const parts: string[] = []
  parts.push(Number(item.minAmount) > 0 ? `满 ¥${Number(item.minAmount).toFixed(0)} 可用` : '无门槛')
  parts.push(item.scopeType === 1 && item.movieTitle ? `限《${item.movieTitle}》` : '全场通用')
  return parts.join(' · ')
}

onMounted(loadAll)
</script>

<template>
  <div class="min-h-screen bg-[#f5f6f8]">
    <AppHeader />

    <main class="mx-auto max-w-4xl px-6 py-8">
      <h1 class="text-lg font-semibold text-slate-900">我的优惠券</h1>
      <p class="mt-1 text-xs text-slate-400">下单选座时可选择一张优惠券抵扣，每笔订单限用一张</p>

      <!-- 领券中心 -->
      <section v-if="claimable.length > 0" class="mt-6">
        <div class="flex items-baseline justify-between">
          <h2 class="text-sm font-medium text-slate-900">领券中心</h2>
          <span class="text-xs text-slate-400">每种券每人限领一张</span>
        </div>

        <div class="mt-3 grid gap-3 sm:grid-cols-2">
          <div
            v-for="item in claimable"
            :key="item.id"
            class="flex items-center justify-between rounded-xl border border-dashed border-accent-200 bg-accent-50/40 px-4 py-3"
          >
            <div class="min-w-0">
              <p class="truncate text-sm font-medium text-slate-900">
                <span class="mr-2 text-accent-600">{{ faceText(item) }}</span>{{ item.name }}
              </p>
              <p class="mt-1 truncate text-[11px] text-slate-500">{{ conditionTextOf(item) }}</p>
              <p class="mt-0.5 text-[11px] text-slate-400">剩余 {{ item.remainQty }} 张</p>
            </div>

            <button
              class="ml-3 shrink-0 rounded-full px-4 py-1.5 text-xs font-medium transition"
              :class="
                item.claimed
                  ? 'cursor-default bg-slate-100 text-slate-400'
                  : 'bg-accent-500 text-white hover:bg-accent-600'
              "
              :disabled="item.claimed || claimingId === item.id"
              @click="handleClaim(item)"
            >
              {{ item.claimed ? '已领取' : claimingId === item.id ? '领取中' : '领取' }}
            </button>
          </div>
        </div>
      </section>

      <div class="mt-5 flex gap-2">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          class="rounded-full px-5 py-2 text-sm transition"
          :class="
            active === tab.key
              ? 'bg-ink-900 font-medium text-white'
              : 'bg-white text-slate-600 hover:bg-slate-100'
          "
          @click="active = tab.key"
        >
          {{ tab.label }}
        </button>
      </div>

      <div v-if="loading" class="mt-6 grid gap-4 sm:grid-cols-2">
        <n-skeleton v-for="i in 2" :key="i" height="120px" :sharp="false" />
      </div>

      <div v-else-if="filtered.length === 0" class="mt-20 text-center text-sm text-slate-400">
        这里还没有优惠券
      </div>

      <div v-else class="mt-6 grid gap-4 sm:grid-cols-2">
        <div
          v-for="c in filtered"
          :key="c.id"
          class="relative flex overflow-hidden rounded-xl bg-white shadow-sm ring-1 ring-black/5"
        >
          <!-- 左侧面额 -->
          <div
            class="flex w-28 shrink-0 flex-col items-center justify-center bg-gradient-to-br from-accent-500 to-accent-600 text-white"
          >
            <span class="text-2xl font-bold">{{ amountText(c) }}</span>
            <span class="mt-1 text-[11px] opacity-80">优惠券</span>
          </div>

          <!-- 右侧信息 -->
          <div class="min-w-0 flex-1 px-4 py-3">
            <p class="truncate text-sm font-medium text-slate-900">{{ c.name }}</p>
            <p class="mt-1 text-xs text-slate-500">{{ conditionText(c) }}</p>
            <p class="mt-2 text-[11px] text-slate-400">
              有效期至 {{ dateText(c.validEnd) }}
            </p>
            <p v-if="c.status === 1" class="mt-1 text-[11px] text-slate-400">已使用</p>
            <p v-else-if="active === 'expired'" class="mt-1 text-[11px] text-slate-400">已失效</p>
          </div>

          <!-- 锯齿分隔 -->
          <div class="absolute inset-y-0 left-28 flex flex-col justify-around">
            <span v-for="i in 6" :key="i" class="h-1.5 w-1.5 rounded-full bg-[#f5f6f8]"></span>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>
