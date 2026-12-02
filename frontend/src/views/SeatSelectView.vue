<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { NSkeleton } from 'naive-ui'

import { getSeatMap } from '@/api/schedule'
import AppHeader from '@/components/AppHeader.vue'
import type { SeatMapVO, SeatVO } from '@/types/api'

const route = useRoute()
const data = ref<SeatMapVO | null>(null)
const loading = ref(true)

onMounted(async () => {
  try {
    data.value = await getSeatMap(route.params.id as string)
  } catch {
    data.value = null
  } finally {
    loading.value = false
  }
})

/** 按行分组，方便逐行渲染 */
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

const SHOW_TYPE: Record<number, string> = { 1: '2D', 2: '3D', 3: 'IMAX', 4: '特色厅' }

function seatClass(seat: SeatVO) {
  if (seat.status === 2) {
    return 'cursor-not-allowed border-slate-200 bg-slate-100 text-slate-300'
  }
  if (seat.status === 1) {
    return 'cursor-not-allowed border-slate-400 bg-slate-400 text-white'
  }
  if (seat.seatType === 1) {
    return 'border-pink-400 bg-pink-50 text-pink-500'
  }
  if (seat.seatType === 2) {
    return 'border-sky-400 bg-sky-50 text-sky-500'
  }
  return 'border-slate-400 bg-white text-slate-400'
}

function seatTitle(seat: SeatVO) {
  const pos = `${seat.rowNo} 排 ${seat.colNo} 座`
  if (seat.status === 1) {
    return `${pos}（已售）`
  }
  if (seat.status === 2) {
    return `${pos}（不可用）`
  }
  if (seat.seatType === 1) {
    return `${pos}（情侣座）`
  }
  if (seat.seatType === 2) {
    return `${pos}（无障碍座）`
  }
  return pos
}

function timeText(t: string) {
  return t.slice(11, 16)
}
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <AppHeader />

    <main class="mx-auto max-w-4xl px-6 py-8">
      <RouterLink
        v-if="data"
        :to="`/movies/${data.schedule.movieId}`"
        class="text-sm text-slate-500 hover:text-slate-900"
      >
        ← 返回场次
      </RouterLink>

      <div v-if="loading" class="mt-8">
        <n-skeleton text width="30%" />
        <n-skeleton height="360px" class="mt-6" :sharp="false" />
      </div>

      <div v-else-if="!data" class="mt-20 text-center text-sm text-slate-400">
        场次不存在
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
            {{ data.schedule.showDate }}
            {{ timeText(data.schedule.startTime) }} 开场
            · ¥{{ data.schedule.basePrice }} / 张
          </p>
        </div>

        <!-- 银幕 -->
        <div class="mt-10">
          <div class="mx-auto max-w-md">
            <div class="h-1.5 rounded-full bg-gradient-to-r from-slate-200 via-slate-400 to-slate-200"></div>
            <p class="mt-2 text-center text-xs tracking-widest text-slate-400">银 幕</p>
          </div>
        </div>

        <!-- 座位图 -->
        <div class="mt-8 overflow-x-auto pb-2">
          <div class="mx-auto w-max min-w-full">
            <div
              v-for="row in rows"
              :key="row.rowNo"
              class="mt-1.5 flex items-center justify-center gap-1.5"
            >
              <span class="w-5 shrink-0 text-right text-xs text-slate-300">
                {{ row.rowNo }}
              </span>
              <div
                class="grid gap-1.5"
                :style="{ gridTemplateColumns: `repeat(${data.schedule.colCount}, 24px)` }"
              >
                <button
                  v-for="seat in row.seats"
                  :key="seat.id"
                  type="button"
                  :title="seatTitle(seat)"
                  :disabled="seat.status !== 0"
                  class="flex h-6 w-6 items-center justify-center rounded-[3px] border text-[10px]"
                  :class="seatClass(seat)"
                >
                  <span v-if="seat.status === 1">×</span>
                </button>
              </div>
              <span class="w-5"></span>
            </div>
          </div>
        </div>

        <!-- 图例 -->
        <div class="mt-8 flex flex-wrap items-center justify-center gap-5 text-xs text-slate-500">
          <span class="flex items-center gap-1.5">
            <i class="h-4 w-4 rounded-[3px] border border-slate-300 bg-white"></i>可选
          </span>
          <span class="flex items-center gap-1.5">
            <i class="h-4 w-4 rounded-[3px] border border-pink-300 bg-pink-50"></i>情侣座
          </span>
          <span class="flex items-center gap-1.5">
            <i class="h-4 w-4 rounded-[3px] border border-sky-300 bg-sky-50"></i>无障碍座
          </span>
          <span class="flex items-center gap-1.5">
            <i class="h-4 w-4 rounded-[3px] bg-slate-300"></i>已售
          </span>
          <span class="flex items-center gap-1.5">
            <i class="h-4 w-4 rounded-[3px] border border-slate-200 bg-slate-100"></i>不可用
          </span>
        </div>

        <p class="mt-8 text-center text-xs text-slate-400">
          共 {{ data.schedule.seatTotal }} 座，已售 {{ data.schedule.seatSold }} 座，
          可选 {{ data.schedule.availableSeats }} 座
        </p>
      </template>
    </main>
  </div>
</template>
