<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { NButton, NSelect, NSkeleton, useMessage } from 'naive-ui'

import { listMyCoupons } from '@/api/coupon'
import { createOrder } from '@/api/order'
import { getSeatMap } from '@/api/schedule'
import AppHeader from '@/components/AppHeader.vue'
import { useUserStore } from '@/stores/user'
import type { SeatMapVO, SeatVO, UserCouponVO } from '@/types/api'

const MAX_TICKETS = 6

const route = useRoute()
const router = useRouter()
const store = useUserStore()
const message = useMessage()
const { t } = useI18n()

const data = ref<SeatMapVO | null>(null)
const loading = ref(true)
const submitting = ref(false)
const selectedIds = ref<number[]>([])

const storageKey = computed(() => `pending_seats_${route.params.id as string}`)

onMounted(async () => {
  try {
    data.value = await getSeatMap(route.params.id as string)
    restoreSelection()
    await loadCoupons()
  } catch {
    data.value = null
  } finally {
    loading.value = false
  }
})

/** 登录跳转前保存的选座结果，回到本页时自动恢复 */
function restoreSelection() {
  if (!data.value) {
    return
  }
  const raw = sessionStorage.getItem(storageKey.value)
  if (!raw) {
    return
  }
  sessionStorage.removeItem(storageKey.value)
  try {
    const ids: number[] = JSON.parse(raw)
    const available = new Set(data.value.seats.filter((s) => s.state === 0).map((s) => s.id))
    selectedIds.value = ids.filter((id) => available.has(id)).slice(0, MAX_TICKETS)
  } catch {
    selectedIds.value = []
  }
}

const rows = computed(() => {
  if (!data.value) {
    return []
  }
  const map = new Map<number, SeatVO[]>()
  for (const s of data.value.seats) {
    if (!map.has(s.rowNo)) {
      map.set(s.rowNo, [])
    }
    map.get(s.rowNo)!.push(s)
  }
  return Array.from(map.entries())
    .sort((a, b) => a[0] - b[0])
    .map(([rowNo, seats]) => ({
      rowNo,
      seats: seats.sort((a, b) => a.colNo - b.colNo),
    }))
})

const selectedSeats = computed(() => {
  if (!data.value) {
    return []
  }
  const map = new Map(data.value.seats.map((s) => [s.id, s]))
  return selectedIds.value
    .map((id) => map.get(id))
    .filter((s): s is SeatVO => Boolean(s))
    .sort((a, b) => a.rowNo - b.rowNo || a.colNo - b.colNo)
})

const totalPrice = computed(() => {
  if (!data.value) {
    return 0
  }
  return Number((data.value.schedule.basePrice * selectedIds.value.length).toFixed(2))
})

const discountRate = computed(() => store.user?.discountRate ?? 1)

const payPrice = computed(() => Number((totalPrice.value * discountRate.value).toFixed(2)))

/* ---------------- 优惠券 ---------------- */
const coupons = ref<UserCouponVO[]>([])
const selectedCouponId = ref<number | null>(null)

/** 会员折后金额，与后端计算口径一致 */
const afterMemberPrice = computed(() => payPrice.value)

/** 有效券：未使用、在有效期内、影片范围匹配（不看金额门槛，未选座时用于提示数量） */
const validCoupons = computed(() => {
  if (!data.value) {
    return []
  }
  const now = Date.now()
  return coupons.value.filter((c) => {
    if (c.status !== 0) return false
    if (new Date(c.validStart).getTime() > now || new Date(c.validEnd).getTime() < now) return false
    if (c.scopeType === 1 && c.movieId && c.movieId !== data.value!.schedule.movieId) return false
    return true
  })
})

/** 当前可选优惠券：未使用、在有效期、满足门槛且影片范围匹配 */
const usableCoupons = computed(() => {
  if (!data.value) {
    return []
  }
  const now = Date.now()
  return coupons.value.filter((c) => {
    if (c.status !== 0) return false
    if (new Date(c.validStart).getTime() > now || new Date(c.validEnd).getTime() < now) return false
    if (c.scopeType === 1 && c.movieId && c.movieId !== data.value!.schedule.movieId) return false
    if (Number(c.minAmount) > afterMemberPrice.value) return false
    return true
  })
})

const couponAmount = computed(() => {
  const c = usableCoupons.value.find((x) => x.id === selectedCouponId.value)
  if (!c) return 0
  const base = afterMemberPrice.value
  let amount = 0
  if (c.couponType === 2) {
    amount = base * (1 - Number(c.discountRate))
  } else {
    amount = Number(c.faceValue)
  }
  return Number(Math.min(amount, base).toFixed(2))
})

const finalPrice = computed(() =>
  Number(Math.max(afterMemberPrice.value - couponAmount.value, 0).toFixed(2)),
)

const couponOptions = computed(() =>
  usableCoupons.value.map((c) => ({
    label:
      c.couponType === 2
        ? `${c.name}（${(Number(c.discountRate) * 10).toFixed(1)} 折）`
        : `${c.name}（减 ¥${Number(c.faceValue).toFixed(0)}）`,
    value: c.id,
  })),
)

async function loadCoupons() {
  if (!store.isLoggedIn) {
    return
  }
  try {
    coupons.value = await listMyCoupons(0)
  } catch {
    coupons.value = []
  }
}

function seatText(seat: SeatVO) {
  return t('seat.seatLabel', { row: seat.rowNo, col: seat.colNo })
}

function toggleSeat(seat: SeatVO) {
  if (seat.state !== 0) {
    return
  }
  const index = selectedIds.value.indexOf(seat.id)
  if (index >= 0) {
    selectedIds.value.splice(index, 1)
    return
  }
  if (selectedIds.value.length >= MAX_TICKETS) {
    message.warning(t('seat.maxWarning', { n: MAX_TICKETS }))
    return
  }
  selectedIds.value.push(seat.id)
}

const SHOW_TYPE: Record<number, string> = { 1: '2D', 2: '3D', 3: 'IMAX' }

function seatClass(seat: SeatVO) {
  if (seat.state === 3) {
    return 'cursor-not-allowed border-slate-200 bg-slate-100 text-slate-300'
  }
  if (seat.state === 1) {
    return 'cursor-not-allowed border-slate-400 bg-slate-400 text-white'
  }
  if (seat.state === 2) {
    return 'cursor-not-allowed border-amber-300 bg-amber-100 text-amber-500'
  }
  if (selectedIds.value.includes(seat.id)) {
    return 'border-brand-600 bg-brand-600 text-white'
  }
  if (seat.seatType === 1) {
    return 'border-pink-400 bg-pink-50 text-pink-500 hover:border-pink-500'
  }
  if (seat.seatType === 2) {
    return 'border-sky-400 bg-sky-50 text-sky-500 hover:border-sky-500'
  }
  return 'border-slate-400 bg-white text-slate-400 hover:border-brand-500 hover:bg-brand-50'
}

function seatTitle(seat: SeatVO) {
  const pos = seatText(seat)
  if (seat.state === 1) {
    return t('seat.seatSold', { pos })
  }
  if (seat.state === 2) {
    return t('seat.seatLocked', { pos })
  }
  if (seat.state === 3) {
    return t('seat.seatUnavailable', { pos })
  }
  if (seat.seatType === 1) {
    return t('seat.seatCouple', { pos })
  }
  if (seat.seatType === 2) {
    return t('seat.seatAccessible', { pos })
  }
  return pos
}

function timeText(tm: string) {
  return tm.slice(11, 16)
}

async function handleSubmit() {
  if (!data.value || selectedIds.value.length === 0) {
    return
  }

  // 未登录：先记住选好的座位，登录后回到本页自动恢复
  if (!store.isLoggedIn) {
    sessionStorage.setItem(storageKey.value, JSON.stringify(selectedIds.value))
    await router.push({ name: 'login', query: { redirect: route.fullPath } })
    return
  }

  submitting.value = true
  try {
    const order = await createOrder({
      scheduleId: data.value.schedule.id,
      seatIds: selectedIds.value,
      userCouponId: selectedCouponId.value ?? undefined,
    })
    await router.replace(`/orders/${order.id}`)
  } catch {
    // 座位被别人抢走时刷新座位图，让用户看到最新状态
    selectedIds.value = []
    try {
      data.value = await getSeatMap(route.params.id as string)
    } catch {
      // 忽略刷新失败
    }
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <AppHeader />

    <main class="mx-auto max-w-4xl px-6 pb-32 pt-8">
      <RouterLink
        v-if="data"
        :to="`/movies/${data.schedule.movieId}`"
        class="text-sm text-slate-500 hover:text-slate-900"
      >
        {{ t('seat.backToSchedule') }}
      </RouterLink>

      <div v-if="loading" class="mt-8">
        <n-skeleton text width="30%" />
        <n-skeleton height="360px" class="mt-6" :sharp="false" />
      </div>

      <div v-else-if="!data" class="mt-20 text-center text-sm text-slate-400">
        {{ t('seat.notFound') }}
      </div>

      <template v-else>
        <div class="mt-4">
          <h1 class="text-lg font-semibold text-slate-900">{{ data.schedule.movieTitle }}</h1>
          <p class="mt-1 text-sm text-slate-500">
            {{ data.schedule.cinemaName }} · {{ data.schedule.hallName }}
            <span v-if="data.schedule.showType">
              · {{ SHOW_TYPE[data.schedule.showType] ?? '2D' }}
            </span>
          </p>
          <p class="mt-1 text-sm text-slate-500">
            {{ data.schedule.showDate }} {{ timeText(data.schedule.startTime) }} · ¥{{
              data.schedule.basePrice
            }}
          </p>
        </div>

        <div class="mt-10">
          <div class="mx-auto max-w-md">
            <div class="h-1.5 rounded-full bg-gradient-to-r from-slate-200 via-slate-400 to-slate-200"></div>
            <p class="mt-2 text-center text-xs tracking-widest text-slate-400">{{ t('seat.screen') }}</p>
          </div>
        </div>

        <div class="mt-8 overflow-x-auto pb-2">
          <div class="mx-auto w-max min-w-full">
            <div
              v-for="row in rows"
              :key="row.rowNo"
              class="mt-1.5 flex items-center justify-center gap-1.5"
            >
              <span class="w-5 shrink-0 text-right text-xs text-slate-300">{{ row.rowNo }}</span>
              <div
                class="grid gap-1.5"
                :style="{ gridTemplateColumns: `repeat(${data.schedule.colCount}, 24px)` }"
              >
                <button
                  v-for="seat in row.seats"
                  :key="seat.id"
                  type="button"
                  :title="seatTitle(seat)"
                  :disabled="seat.state !== 0"
                  class="flex h-6 w-6 items-center justify-center rounded-[3px] border text-[10px]"
                  :class="seatClass(seat)"
                  @click="toggleSeat(seat)"
                >
                  <span v-if="seat.state === 1">×</span>
                  <span v-else-if="seat.state === 2" class="text-[9px] leading-none">锁</span>
                </button>
              </div>
              <span class="w-5"></span>
            </div>
          </div>
        </div>

        <div class="mt-8 flex flex-wrap items-center justify-center gap-5 text-xs text-slate-500">
          <span class="flex items-center gap-1.5">
            <i class="h-4 w-4 rounded-[3px] border border-slate-400 bg-white"></i>
            {{ t('seat.legendAvailable') }}
          </span>
          <span class="flex items-center gap-1.5">
            <i class="h-4 w-4 rounded-[3px] border border-brand-600 bg-brand-600"></i>
            {{ t('seat.legendSelected') }}
          </span>
          <span class="flex items-center gap-1.5">
            <i class="h-4 w-4 rounded-[3px] border border-pink-400 bg-pink-50"></i>
            {{ t('seat.legendCouple') }}
          </span>
          <span class="flex items-center gap-1.5">
            <i class="h-4 w-4 rounded-[3px] border border-sky-400 bg-sky-50"></i>
            {{ t('seat.legendAccessible') }}
          </span>
          <span class="flex items-center gap-1.5">
            <i class="h-4 w-4 rounded-[3px] border border-amber-300 bg-amber-100"></i>
            {{ t('seat.legendLocked') }}
          </span>
          <span class="flex items-center gap-1.5">
            <i class="h-4 w-4 rounded-[3px] bg-slate-400"></i>
            {{ t('seat.legendSold') }}
          </span>
          <span class="flex items-center gap-1.5">
            <i class="h-4 w-4 rounded-[3px] border border-slate-200 bg-slate-100"></i>
            {{ t('seat.legendUnavailable') }}
          </span>
        </div>

        <p class="mt-8 text-center text-xs text-slate-400">
          {{ t('seat.summary', {
            total: data.schedule.seatTotal,
            sold: data.schedule.seatSold,
            avail: data.schedule.availableSeats,
          }) }}
        </p>
      </template>
    </main>

    <div v-if="data" class="fixed inset-x-0 bottom-0 border-t border-slate-200 bg-white">
      <div class="mx-auto flex max-w-4xl items-center justify-between gap-4 px-6 py-3">
        <div class="min-w-0">
          <p v-if="selectedSeats.length === 0" class="text-sm text-slate-400">
            {{ t('seat.selectHint', { n: MAX_TICKETS }) }}
          </p>
          <template v-else>
            <p class="truncate text-sm text-slate-900">
              {{ selectedSeats.map(seatText).join('、') }}
            </p>
            <p class="mt-0.5 text-xs text-slate-500">
              {{ t('seat.tickets', { n: selectedSeats.length }) }}
              <span v-if="discountRate < 1">
                {{ t('seat.memberDiscount', { rate: (discountRate * 10).toFixed(1) }) }}
              </span>
            </p>
          </template>
        </div>

        <div class="flex shrink-0 items-center gap-4">
          <!-- 优惠券入口：始终占位，避免用户找不到选券位置 -->
          <div class="w-60">
            <RouterLink
              v-if="!store.isLoggedIn"
              to="/login"
              class="flex h-8 items-center justify-center rounded-md border border-dashed border-slate-300 text-xs text-slate-400 hover:border-accent-300 hover:text-accent-600"
            >
              登录后可使用优惠券
            </RouterLink>

            <p
              v-else-if="selectedSeats.length === 0"
              class="flex h-8 items-center justify-center rounded-md border border-dashed border-slate-200 text-xs text-slate-400"
            >
              {{ validCoupons.length > 0 ? `选座后可用优惠券（${validCoupons.length} 张）` : '暂无优惠券' }}
            </p>

            <n-select
              v-else-if="usableCoupons.length > 0"
              v-model:value="selectedCouponId"
              :options="couponOptions"
              clearable
              size="small"
              placeholder="选择优惠券"
            />

            <RouterLink
              v-else
              to="/coupons"
              class="flex h-8 items-center justify-center rounded-md border border-dashed border-slate-300 text-xs text-slate-400 hover:border-accent-300 hover:text-accent-600"
            >
              暂无可用优惠券，去领券
            </RouterLink>
          </div>

          <div class="text-right">
            <p class="text-base font-semibold text-slate-900">¥{{ finalPrice }}</p>
            <p v-if="couponAmount > 0" class="text-xs text-accent-600">已优惠 ¥{{ couponAmount }}</p>
            <p
              v-else-if="discountRate < 1 && totalPrice > payPrice"
              class="text-xs text-slate-400"
            >
              {{ t('seat.original', { price: totalPrice }) }}
            </p>
          </div>
          <n-button
            type="primary"
            size="large"
            :disabled="selectedSeats.length === 0"
            :loading="submitting"
            @click="handleSubmit"
          >
            {{ t('seat.confirm') }}
          </n-button>
        </div>
      </div>
    </div>
  </div>
</template>
