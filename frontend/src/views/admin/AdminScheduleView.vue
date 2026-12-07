<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { NButton, NInputNumber, NModal, NSelect, useMessage } from 'naive-ui'

import { listCinemas } from '@/api/admin/cinema'
import { listHalls } from '@/api/admin/hall'
import { listAdminMovies } from '@/api/admin/movie'
import {
  batchSchedules,
  createSchedule,
  listAdminSchedules,
  updateSchedulePrice,
  updateScheduleStatus,
  autoSchedule,
  getFreeSlots,
  type AutoSchedulePayload,
  type ScheduleBatchPayload,
  type ScheduleSavePayload,
} from '@/api/admin/schedule'
import { useAdminStore } from '@/stores/admin'
import type { HallVO, CinemaVO } from '@/types/admin'
import type { MovieVO, ScheduleVO } from '@/types/api'

const message = useMessage()
const store = useAdminStore()
const isSuper = computed(() => store.admin?.role === 2)

const cinemas = ref<CinemaVO[]>([])
const halls = ref<HallVO[]>([])
const movies = ref<MovieVO[]>([])

const cinemaId = ref<number | null>(null)
function todayKey() {
  const d = new Date()
  const m = `${d.getMonth() + 1}`.padStart(2, '0')
  const day = `${d.getDate()}`.padStart(2, '0')
  return `${d.getFullYear()}-${m}-${day}`
}

/** 默认只看当天，避免一次列出几百条 */
const filterDate = ref(todayKey())
const filterMovieId = ref<number | null>(null)
const filterHallId = ref<number | null>(null)
const filterStatus = ref(-1)

const rows = ref<ScheduleVO[]>([])
const loading = ref(false)

const cinemaOptions = computed(() => cinemas.value.map((c) => ({ label: c.name, value: c.id })))
const hallOptions = computed(() =>
  halls.value.map((h) => ({ label: `${h.hallNo} ${h.name}`, value: h.id })),
)
const movieOptions = computed(() => movies.value.map((m) => ({ label: m.title, value: m.id })))
const statusOptions = [
  { label: '全部状态', value: -1 },
  { label: '售票中', value: 1 },
  { label: '已停售', value: 0 },
]

const SHOW_TYPE: Record<number, string> = { 1: '2D', 2: '3D', 3: 'IMAX', 4: '特色厅' }
const typeOptions = Object.entries(SHOW_TYPE).map(([v, l]) => ({ label: l, value: Number(v) }))
const langOptions = [
  { label: '原版', value: 1 },
  { label: '国语', value: 2 },
]

async function loadBaseData() {
  try {
    cinemas.value = await listCinemas()
    if (cinemas.value.length > 0 && cinemaId.value === null) {
      cinemaId.value = cinemas.value[0].id
    }
    const data = await listAdminMovies({ page: 1, size: 50 })
    movies.value = data.records
    await loadHalls()
  } catch {
    // 错误由请求层提示
  }
}

async function loadHalls() {
  if (cinemaId.value === null) {
    halls.value = []
    return
  }
  try {
    halls.value = await listHalls(cinemaId.value)
  } catch {
    halls.value = []
  }
}

async function load() {
  loading.value = true
  try {
    rows.value = await listAdminSchedules({
      cinemaId: cinemaId.value ?? undefined,
      date: filterDate.value || undefined,
      movieId: filterMovieId.value ?? undefined,
      hallId: filterHallId.value ?? undefined,
      status: filterStatus.value < 0 ? undefined : filterStatus.value,
    })
  } catch {
    rows.value = []
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await loadBaseData()
  await load()
})

async function changeCinema(value: number) {
  cinemaId.value = value
  filterHallId.value = null
  await loadHalls()
  await load()
}

function timeText(v: string) {
  return v.slice(11, 16)
}

/* ---------------- 单条添加 ---------------- */
const singleShow = ref(false)
const singleSaving = ref(false)
const singleForm = reactive<ScheduleSavePayload>({
  hallId: 0,
  movieId: 0,
  showDate: '',
  startTime: '10:00',
  showType: 1,
  langType: 1,
  basePrice: 45,
})

function openSingle() {
  Object.assign(singleForm, {
    cinemaId: cinemaId.value ?? undefined,
    hallId: halls.value[0]?.id ?? 0,
    movieId: movies.value[0]?.id ?? 0,
    showDate: '',
    startTime: '10:00',
    showType: 1,
    langType: 1,
    basePrice: 45,
  })
  singleShow.value = true
}

async function saveSingle() {
  if (!singleForm.hallId || !singleForm.movieId || !singleForm.showDate) {
    message.warning('请选择影厅、影片与日期')
    return
  }
  singleSaving.value = true
  try {
    await createSchedule({ ...singleForm, cinemaId: cinemaId.value ?? undefined })
    message.success('场次已添加')
    singleShow.value = false
    await load()
  } catch {
    // 错误由请求层提示
  } finally {
    singleSaving.value = false
  }
}

/* ---------------- 批量排片 ---------------- */
const batchShow = ref(false)
const batchSaving = ref(false)
const batchForm = reactive<ScheduleBatchPayload>({
  hallId: 0,
  movieId: 0,
  startDate: '',
  endDate: '',
  firstStart: '10:00',
  perDay: 3,
  intervalMin: 20,
  basePrice: 45,
  showType: 1,
  langType: 1,
})

function openBatch() {
  Object.assign(batchForm, {
    cinemaId: cinemaId.value ?? undefined,
    hallId: halls.value[0]?.id ?? 0,
    movieId: movies.value[0]?.id ?? 0,
    startDate: '',
    endDate: '',
    firstStart: '10:00',
    perDay: 3,
    intervalMin: 20,
    basePrice: 45,
    showType: 1,
    langType: 1,
  })
  batchShow.value = true
}

async function saveBatch() {
  if (!batchForm.hallId || !batchForm.movieId || !batchForm.startDate || !batchForm.endDate) {
    message.warning('请选择影厅、影片与日期区间')
    return
  }
  batchSaving.value = true
  try {
    const result = await batchSchedules({ ...batchForm, cinemaId: cinemaId.value ?? undefined })
    message.success(result.message || `成功生成 ${result.created} 个场次`)
    batchShow.value = false
    await load()
  } catch {
    // 错误由请求层提示
  } finally {
    batchSaving.value = false
  }
}

/* ---------------- 改价 ---------------- */
const priceShow = ref(false)
const priceSaving = ref(false)
const priceTarget = ref<ScheduleVO | null>(null)
const priceValue = ref(0)

function openPrice(s: ScheduleVO) {
  priceTarget.value = s
  priceValue.value = s.basePrice
  priceShow.value = true
}

async function savePrice() {
  if (!priceTarget.value) {
    return
  }
  priceSaving.value = true
  try {
    await updateSchedulePrice(priceTarget.value.id, priceValue.value)
    message.success('票价已更新，仅影响此后生成的订单')
    priceShow.value = false
    await load()
  } catch {
    // 错误由请求层提示
  } finally {
    priceSaving.value = false
  }
}

async function toggleStatus(s: ScheduleVO) {
  try {
    await updateScheduleStatus(s.id, s.status === 1 ? 0 : 1)
    message.success(s.status === 1 ? '已停售' : '已恢复售票')
    await load()
  } catch {
    // 错误由请求层提示
  }
}

/* ---------------- 空档查询 ---------------- */
const slotShow = ref(false)
const slotLoading = ref(false)
const slotHallId = ref(0)
const slotDate = ref(todayKey())
const slotData = ref<import('@/api/admin/schedule').FreeSlot | null>(null)

function openSlots() {
  slotHallId.value = halls.value[0]?.id ?? 0
  slotDate.value = filterDate.value || todayKey()
  slotData.value = null
  slotShow.value = true
  void querySlots()
}

async function querySlots() {
  if (!slotHallId.value || !slotDate.value) {
    return
  }
  slotLoading.value = true
  try {
    slotData.value = await getFreeSlots(slotHallId.value, slotDate.value)
  } catch {
    slotData.value = null
  } finally {
    slotLoading.value = false
  }
}

function clock(v: string) {
  return v.slice(11, 16)
}

/* ---------------- 智能排片 ---------------- */
const autoShow = ref(false)
const autoSaving = ref(false)
const autoForm = reactive<AutoSchedulePayload>({
  hallId: 0,
  movieId: 0,
  startDate: '',
  endDate: '',
  perDay: 2,
  basePrice: 45,
  showType: 1,
  langType: 1,
})

function openAuto() {
  Object.assign(autoForm, {
    cinemaId: cinemaId.value ?? undefined,
    hallId: halls.value[0]?.id ?? 0,
    movieId: movies.value[0]?.id ?? 0,
    startDate: '',
    endDate: '',
    perDay: 2,
    basePrice: 45,
    showType: 1,
    langType: 1,
  })
  autoShow.value = true
}

async function saveAuto() {
  if (!autoForm.hallId || !autoForm.movieId || !autoForm.startDate || !autoForm.endDate) {
    message.warning('请选择影厅、影片与日期区间')
    return
  }
  autoSaving.value = true
  try {
    const result = await autoSchedule({ ...autoForm, cinemaId: cinemaId.value ?? undefined })
    message.success(result.message || `成功生成 ${result.created} 个场次`)
    if (result.failedDays > 0) {
      message.warning(`${result.failedDays} 天没有足够空档：${result.failedDates.join('、')}`)
    }
    autoShow.value = false
    await load()
  } catch {
    // 错误由请求层提示
  } finally {
    autoSaving.value = false
  }
}
</script>

<template>
  <div>
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div class="flex flex-wrap items-center gap-2">
        <div class="w-44">
          <n-select
            :value="cinemaId"
            :options="cinemaOptions"
            :disabled="!isSuper && cinemas.length <= 1"
            placeholder="影院"
            @update:value="changeCinema"
          />
        </div>
        <input
          v-model="filterDate"
          type="date"
          class="rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
        />
        <div class="w-40">
          <n-select
            v-model:value="filterMovieId"
            :options="movieOptions"
            clearable
            placeholder="影片"
          />
        </div>
        <div class="w-40">
          <n-select
            v-model:value="filterHallId"
            :options="hallOptions"
            clearable
            placeholder="影厅"
          />
        </div>
        <div class="w-32">
          <n-select v-model:value="filterStatus" :options="statusOptions" />
        </div>
        <n-button @click="load">查询</n-button>
      </div>

      <div class="flex gap-2">
        <n-button @click="openSlots">查看空档</n-button>
        <n-button @click="openSingle">添加场次</n-button>
        <n-button @click="openBatch">批量排片</n-button>
        <n-button type="primary" @click="openAuto">智能排片</n-button>
      </div>
    </div>

    <div class="mt-4 overflow-hidden rounded-xl border border-slate-200 bg-white">
      <table class="w-full text-sm">
        <thead class="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
          <tr>
            <th class="px-3 py-3 font-medium">日期</th>
            <th class="px-3 py-3 font-medium">时间</th>
            <th class="px-3 py-3 font-medium">影片</th>
            <th class="px-3 py-3 font-medium">影厅</th>
            <th class="px-3 py-3 font-medium">制式</th>
            <th class="px-3 py-3 font-medium">票价</th>
            <th class="px-3 py-3 font-medium">已售/总</th>
            <th class="px-3 py-3 font-medium">状态</th>
            <th class="px-3 py-3 text-right font-medium">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-if="loading">
            <td colspan="9" class="px-3 py-10 text-center text-slate-400">加载中…</td>
          </tr>
          <tr v-else-if="rows.length === 0">
            <td colspan="9" class="px-3 py-10 text-center text-slate-400">暂无场次</td>
          </tr>
          <tr v-for="s in rows" :key="s.id" class="hover:bg-slate-50/60">
            <td class="px-3 py-2 text-slate-500">{{ s.showDate }}</td>
            <td class="px-3 py-2 text-slate-700">
              {{ timeText(s.startTime) }} - {{ timeText(s.endTime) }}
            </td>
            <td class="px-3 py-2 font-medium text-slate-900">{{ s.movieTitle }}</td>
            <td class="px-3 py-2 text-slate-500">{{ s.hallName }}</td>
            <td class="px-3 py-2 text-slate-500">{{ SHOW_TYPE[s.showType] ?? '-' }}</td>
            <td class="px-3 py-2 text-slate-700">¥{{ s.basePrice }}</td>
            <td class="px-3 py-2 text-slate-500">{{ s.seatSold }} / {{ s.seatTotal }}</td>
            <td class="px-3 py-2">
              <span
                class="rounded-full px-2 py-0.5 text-xs"
                :class="s.status === 1 ? 'bg-emerald-50 text-emerald-600' : 'bg-slate-100 text-slate-500'"
              >
                {{ s.status === 1 ? '售票中' : '已停售' }}
              </span>
            </td>
            <td class="px-3 py-2 text-right">
              <button class="text-xs text-brand-600 hover:underline" @click="openPrice(s)">改价</button>
              <button
                class="ml-3 text-xs hover:underline"
                :class="s.status === 1 ? 'text-amber-600' : 'text-emerald-600'"
                @click="toggleStatus(s)"
              >
                {{ s.status === 1 ? '停售' : '恢复' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p class="mt-2 text-xs text-slate-400">最多显示最近 300 条，可用日期与影片缩小范围</p>

    <!-- 单条添加 -->
    <n-modal v-model:show="singleShow" preset="card" class="max-w-[520px]" title="添加场次">
      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <label class="text-sm space-y-1">
          <span class="text-slate-500">影厅 *</span>
          <n-select v-model:value="singleForm.hallId" :options="hallOptions" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">影片 *</span>
          <n-select v-model:value="singleForm.movieId" :options="movieOptions" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">放映日期 *</span>
          <input
            v-model="singleForm.showDate"
            type="date"
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">开场时间 *</span>
          <input
            v-model="singleForm.startTime"
            type="time"
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">制式</span>
          <n-select v-model:value="singleForm.showType" :options="typeOptions" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">语言版本</span>
          <n-select v-model:value="singleForm.langType" :options="langOptions" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">票价</span>
          <n-input-number v-model:value="singleForm.basePrice" :min="1" class="w-full" />
        </label>
      </div>
      <template #footer>
        <div class="flex justify-end gap-2">
          <n-button @click="singleShow = false">取消</n-button>
          <n-button type="primary" :loading="singleSaving" @click="saveSingle">保存</n-button>
        </div>
      </template>
    </n-modal>

    <!-- 批量排片 -->
    <n-modal v-model:show="batchShow" preset="card" class="max-w-[560px]" title="批量排片">
      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <label class="text-sm space-y-1">
          <span class="text-slate-500">影厅 *</span>
          <n-select v-model:value="batchForm.hallId" :options="hallOptions" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">影片 *</span>
          <n-select v-model:value="batchForm.movieId" :options="movieOptions" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">起始日期 *</span>
          <input
            v-model="batchForm.startDate"
            type="date"
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">结束日期 *</span>
          <input
            v-model="batchForm.endDate"
            type="date"
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">首场时间</span>
          <input
            v-model="batchForm.firstStart"
            type="time"
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">每天场次</span>
          <n-input-number v-model:value="batchForm.perDay" :min="1" :max="20" class="w-full" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">场间间隔（分钟）</span>
          <n-input-number v-model:value="batchForm.intervalMin" :min="0" :max="120" class="w-full" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">票价</span>
          <n-input-number v-model:value="batchForm.basePrice" :min="1" class="w-full" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">制式</span>
          <n-select v-model:value="batchForm.showType" :options="typeOptions" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">语言版本</span>
          <n-select v-model:value="batchForm.langType" :options="langOptions" />
        </label>
        <p class="text-xs text-slate-400 sm:col-span-2">
          生成时会校验同厅时间重叠、15 分钟清场间隔、影片档期与营业时间，任一不满足则整批回滚。
        </p>
      </div>
      <template #footer>
        <div class="flex justify-end gap-2">
          <n-button @click="batchShow = false">取消</n-button>
          <n-button type="primary" :loading="batchSaving" @click="saveBatch">生成</n-button>
        </div>
      </template>
    </n-modal>

    <!-- 改价 -->
    <n-modal v-model:show="priceShow" preset="card" class="max-w-[380px]" title="修改票价">
      <p class="text-sm text-slate-500">
        {{ priceTarget?.movieTitle }} · {{ priceTarget?.hallName }} ·
        {{ priceTarget ? timeText(priceTarget.startTime) : '' }}
      </p>
      <label class="mt-4 block text-sm space-y-1">
        <span class="text-slate-500">新票价</span>
        <n-input-number v-model:value="priceValue" :min="1" class="w-full" />
      </label>
      <template #footer>
        <div class="flex justify-end gap-2">
          <n-button @click="priceShow = false">取消</n-button>
          <n-button type="primary" :loading="priceSaving" @click="savePrice">保存</n-button>
        </div>
      </template>
    </n-modal>

    <!-- 空档查询 -->
    <n-modal v-model:show="slotShow" preset="card" class="max-w-[520px]" title="影厅空档">
      <div class="flex items-end gap-2">
        <label class="flex-1 text-sm space-y-1">
          <span class="text-slate-500">影厅</span>
          <n-select v-model:value="slotHallId" :options="hallOptions" />
        </label>
        <label class="flex-1 text-sm space-y-1">
          <span class="text-slate-500">日期</span>
          <input
            v-model="slotDate"
            type="date"
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>
        <n-button :loading="slotLoading" @click="querySlots">查询</n-button>
      </div>

      <div v-if="slotData" class="mt-5 space-y-4">
        <p class="text-xs text-slate-400">
          营业时间 {{ slotData.openTime.slice(0, 5) }} - {{ slotData.closeTime.slice(0, 5) }}，
          空闲已扣除场次前后各 15 分钟清场间隔
        </p>

        <div>
          <p class="text-sm font-medium text-slate-700">已排场次（{{ slotData.occupied.length }}）</p>
          <div v-if="slotData.occupied.length === 0" class="mt-1 text-xs text-slate-400">
            当天还没有排片
          </div>
          <div v-else class="mt-2 flex flex-wrap gap-2">
            <span
              v-for="(o, i) in slotData.occupied"
              :key="i"
              class="rounded bg-slate-100 px-2 py-1 text-xs text-slate-600"
            >
              {{ clock(o.start) }} - {{ clock(o.end) }}
            </span>
          </div>
        </div>

        <div>
          <p class="text-sm font-medium text-slate-700">可排片空档（{{ slotData.free.length }}）</p>
          <div v-if="slotData.free.length === 0" class="mt-1 text-xs text-slate-400">
            当天已排满
          </div>
          <div v-else class="mt-2 flex flex-wrap gap-2">
            <span
              v-for="(f, i) in slotData.free"
              :key="i"
              class="rounded bg-emerald-50 px-2 py-1 text-xs text-emerald-700"
            >
              {{ clock(f.start) }} - {{ clock(f.end) }}
            </span>
          </div>
        </div>
      </div>
    </n-modal>

    <!-- 智能排片 -->
    <n-modal v-model:show="autoShow" preset="card" class="max-w-[560px]" title="智能排片">
      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <label class="text-sm space-y-1">
          <span class="text-slate-500">影厅 *</span>
          <n-select v-model:value="autoForm.hallId" :options="hallOptions" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">影片 *</span>
          <n-select v-model:value="autoForm.movieId" :options="movieOptions" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">起始日期 *</span>
          <input
            v-model="autoForm.startDate"
            type="date"
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">结束日期 *</span>
          <input
            v-model="autoForm.endDate"
            type="date"
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">每天场次</span>
          <n-input-number v-model:value="autoForm.perDay" :min="1" :max="20" class="w-full" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">票价</span>
          <n-input-number v-model:value="autoForm.basePrice" :min="1" class="w-full" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">制式</span>
          <n-select v-model:value="autoForm.showType" :options="typeOptions" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">语言版本</span>
          <n-select v-model:value="autoForm.langType" :options="langOptions" />
        </label>
        <p class="text-xs text-slate-400 sm:col-span-2">
          系统会在营业时间内自动寻找空档，按片长与 15 分钟清场间隔逐场安插，
          跳过影片档期之外的日期。
        </p>
      </div>
      <template #footer>
        <div class="flex justify-end gap-2">
          <n-button @click="autoShow = false">取消</n-button>
          <n-button type="primary" :loading="autoSaving" @click="saveAuto">开始排片</n-button>
        </div>
      </template>
    </n-modal>
  </div>
</template>
