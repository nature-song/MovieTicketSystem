<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink, useRoute } from 'vue-router'

import { getMovie } from '@/api/movie'
import { listSchedules } from '@/api/schedule'
import AppHeader from '@/components/AppHeader.vue'
import type { MovieVO, ScheduleVO } from '@/types/api'

const route = useRoute()
const { t, locale } = useI18n()

const movie = ref<MovieVO | null>(null)
const loading = ref(true)

const schedules = ref<ScheduleVO[]>([])
const scheduleLoading = ref(false)

function toKey(d: Date) {
  const m = `${d.getMonth() + 1}`.padStart(2, '0')
  const day = `${d.getDate()}`.padStart(2, '0')
  return `${d.getFullYear()}-${m}-${day}`
}

const todayKey = toKey(new Date())
const activeDate = ref(todayKey)

/** 未来 7 天，星期名跟随当前语言 */
const dates = computed(() =>
  Array.from({ length: 7 }, (_, i) => {
    const d = new Date()
    d.setDate(d.getDate() + i)
    const label =
      i === 0
        ? t('movieDetail.today')
        : i === 1
          ? t('movieDetail.tomorrow')
          : new Intl.DateTimeFormat(locale.value, { weekday: 'short' }).format(d)
    return { key: toKey(d), label, day: `${d.getMonth() + 1}/${d.getDate()}` }
  }),
)

const groups = computed(() => {
  const map = new Map<number, { name: string; address: string; items: ScheduleVO[] }>()
  for (const s of schedules.value) {
    if (!map.has(s.cinemaId)) {
      map.set(s.cinemaId, { name: s.cinemaName, address: s.address ?? '', items: [] })
    }
    map.get(s.cinemaId)!.items.push(s)
  }
  return Array.from(map.values())
})

const SHOW_TYPE: Record<number, string> = { 1: '2D', 2: '3D', 3: 'IMAX' }

async function fetchSchedules(key: string) {
  if (!movie.value) {
    return []
  }
  try {
    return await listSchedules(movie.value.id, key)
  } catch {
    return []
  }
}

async function loadSchedules() {
  scheduleLoading.value = true
  schedules.value = await fetchSchedules(activeDate.value)
  scheduleLoading.value = false
}

/** 跳过由初次定位触发的 watch 重复请求 */
let skipWatch = false

/**
 * 打开页面时自动定位到第一个有场次的日期。
 * 当天场次可能已经全部过期，直接显示空列表体验很差。
 */
async function resolveInitialDate() {
  scheduleLoading.value = true
  try {
    for (const d of dates.value) {
      const list = await fetchSchedules(d.key)
      if (list.length > 0) {
        if (d.key !== activeDate.value) {
          skipWatch = true
          activeDate.value = d.key
        }
        schedules.value = list
        return
      }
    }
    schedules.value = []
  } finally {
    scheduleLoading.value = false
  }
}

onMounted(async () => {
  try {
    movie.value = await getMovie(route.params.id as string)
    await resolveInitialDate()
  } catch {
    movie.value = null
  } finally {
    loading.value = false
  }
})

watch(activeDate, () => {
  if (skipWatch) {
    skipWatch = false
    return
  }
  loadSchedules()
})

function timeText(tm: string) {
  return tm.slice(11, 16)
}
</script>

<template>
  <div class="min-h-screen bg-[#f5f6f8]">
    <AppHeader />

    <!-- 影片主视觉 -->
    <section class="relative overflow-hidden bg-ink-900 text-white">
      <div class="hero-glow absolute inset-0"></div>
      <div class="relative mx-auto max-w-5xl px-6 py-8">
        <RouterLink to="/" class="text-xs text-white/50 transition hover:text-white">
          ← {{ t('common.back') }}
        </RouterLink>

        <div v-if="loading" class="mt-6 flex gap-8">
          <div class="h-[300px] w-[200px] shrink-0 animate-pulse rounded-xl bg-white/10"></div>
          <div class="flex-1 space-y-3 pt-2">
            <div class="h-8 w-2/5 animate-pulse rounded bg-white/10"></div>
            <div class="h-4 w-1/3 animate-pulse rounded bg-white/10"></div>
            <div class="h-4 w-3/5 animate-pulse rounded bg-white/10"></div>
          </div>
        </div>

        <div v-else-if="!movie" class="py-24 text-center text-sm text-white/40">
          {{ t('movieDetail.notFound') }}
        </div>

        <div v-else class="mt-6 flex flex-col gap-8 sm:flex-row">
          <div
            class="w-[180px] shrink-0 overflow-hidden rounded-xl bg-white/5 shadow-[0_16px_40px_rgba(0,0,0,0.5)] ring-1 ring-white/10"
          >
            <img
              v-if="movie.poster"
              :src="movie.poster"
              :alt="movie.title"
              class="aspect-[2/3] w-full object-cover"
            />
            <div
              v-else
              class="poster-fallback flex aspect-[2/3] items-center justify-center text-5xl font-semibold text-white/25"
            >
              {{ movie.title.slice(0, 1) }}
            </div>
          </div>

          <div class="min-w-0 flex-1">
            <h1 class="text-3xl font-bold tracking-tight">{{ movie.title }}</h1>

            <div class="mt-3 flex flex-wrap items-center gap-4 text-sm text-white/60">
              <span v-if="movie.avgScore > 0" class="flex items-baseline gap-1.5">
                <span class="text-2xl font-semibold text-accent-400">
                  {{ movie.avgScore.toFixed(1) }}
                </span>
                <span class="text-white/35">/ 5.0</span>
              </span>
              <span v-else class="text-white/35">{{ t('movieDetail.noScore') }}</span>
              <span class="h-3 w-px bg-white/20"></span>
              <span>{{ movie.genre }}</span>
              <span class="h-3 w-px bg-white/20"></span>
              <span>{{ movie.duration }} {{ t('common.minutes') }}</span>
              <span v-if="movie.releaseDate" class="h-3 w-px bg-white/20"></span>
              <span v-if="movie.releaseDate">{{ movie.releaseDate }}</span>
            </div>

            <dl class="mt-4 grid grid-cols-[64px_1fr] gap-x-4 gap-y-1.5 text-sm">
              <dt class="text-white/40">{{ t('movieDetail.director') }}</dt>
              <dd class="text-white/80">{{ movie.director || '-' }}</dd>
              <dt class="text-white/40">{{ t('movieDetail.cast') }}</dt>
              <dd class="text-white/80">{{ movie.actors || '-' }}</dd>
            </dl>

            <p v-if="movie.intro" class="mt-4 max-w-xl text-sm leading-relaxed text-white/55">
              {{ movie.intro }}
            </p>
          </div>
        </div>
      </div>
    </section>

    <main class="mx-auto max-w-5xl px-6 py-8">
      <section class="rounded-2xl bg-white p-6 shadow-sm ring-1 ring-black/5">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <h2 class="text-base font-semibold text-slate-900">
            {{ t('movieDetail.selectSchedule') }}
          </h2>
          <span class="text-xs text-slate-400">选择日期与场次，进入选座</span>
        </div>

        <!-- 日期 -->
        <div class="no-scrollbar mt-4 flex gap-2 overflow-x-auto pb-1">
          <button
            v-for="d in dates"
            :key="d.key"
            class="flex shrink-0 flex-col items-center rounded-xl px-4 py-2 transition"
            :class="
              activeDate === d.key
                ? 'bg-accent-500 text-white shadow-[0_4px_14px_rgba(255,95,22,0.3)]'
                : 'bg-slate-50 text-slate-600 hover:bg-slate-100'
            "
            @click="activeDate = d.key"
          >
            <span class="text-xs opacity-80">{{ d.label }}</span>
            <span class="mt-0.5 text-sm font-semibold">{{ d.day }}</span>
          </button>
        </div>

        <div v-if="scheduleLoading" class="mt-8 text-sm text-slate-400">
          {{ t('common.loading') }}
        </div>

        <div v-else-if="groups.length === 0" class="mt-14 text-center text-sm text-slate-400">
          {{ t('movieDetail.noSchedule') }}
        </div>

        <div v-else class="mt-6 space-y-7">
          <div v-for="g in groups" :key="g.name">
            <div class="flex items-baseline gap-2">
              <h3 class="text-sm font-semibold text-slate-900">{{ g.name }}</h3>
              <span class="truncate text-xs text-slate-400">{{ g.address }}</span>
            </div>

            <div class="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              <RouterLink
                v-for="s in g.items"
                :key="s.id"
                :to="`/schedules/${s.id}/seats`"
                class="group flex items-center justify-between rounded-xl border border-slate-200 bg-white px-4 py-3 transition hover:border-accent-300 hover:bg-accent-50/40 hover:shadow-sm"
              >
                <div>
                  <p class="text-lg font-semibold text-slate-900">{{ timeText(s.startTime) }}</p>
                  <p class="mt-0.5 text-xs text-slate-500">
                    {{ s.hallName }} · {{ SHOW_TYPE[s.showType] ?? '2D' }}
                  </p>
                </div>
                <div class="text-right">
                  <p class="text-base font-semibold text-accent-600">¥{{ s.basePrice }}</p>
                  <p class="mt-0.5 text-xs text-slate-400">
                    {{ t('movieDetail.remain', { n: s.availableSeats }) }}
                  </p>
                </div>
              </RouterLink>
            </div>
          </div>
        </div>
      </section>

      <p class="mt-6 text-center text-xs text-slate-400">
        {{ t('app.name') }} · {{ t('app.tagline') }}
      </p>
    </main>
  </div>
</template>
