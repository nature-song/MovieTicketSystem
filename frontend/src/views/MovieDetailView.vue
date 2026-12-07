<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink, useRoute } from 'vue-router'
import { NSkeleton } from 'naive-ui'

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
  <div class="min-h-screen bg-slate-50">
    <AppHeader />

    <main class="mx-auto max-w-4xl px-6 py-8">
      <RouterLink to="/" class="text-sm text-slate-500 hover:text-slate-900">
        ← {{ t('common.back') }}
      </RouterLink>

      <div v-if="loading" class="mt-8 flex gap-8">
        <n-skeleton height="300px" width="200px" :sharp="false" />
        <div class="flex-1 space-y-3">
          <n-skeleton text width="40%" />
          <n-skeleton text width="60%" />
          <n-skeleton text :repeat="3" />
        </div>
      </div>

      <div v-else-if="!movie" class="mt-20 text-center text-sm text-slate-400">
        {{ t('movieDetail.notFound') }}
      </div>

      <template v-else>
        <div class="mt-6 flex flex-col gap-8 sm:flex-row">
          <div class="w-full max-w-[180px] shrink-0 overflow-hidden rounded-xl bg-slate-100">
            <img
              v-if="movie.poster"
              :src="movie.poster"
              :alt="movie.title"
              class="h-full w-full object-cover"
            />
            <div
              v-else
              class="flex aspect-[2/3] items-center justify-center text-5xl font-semibold text-slate-300"
            >
              {{ movie.title.slice(0, 1) }}
            </div>
          </div>

          <div class="min-w-0 flex-1">
            <h1 class="text-2xl font-semibold text-slate-900">{{ movie.title }}</h1>
            <p class="mt-2 text-sm text-slate-500">
              {{ movie.genre }} · {{ movie.duration }} {{ t('common.minutes') }}
              <span v-if="movie.releaseDate"> · {{ movie.releaseDate }}</span>
            </p>

            <dl class="mt-5 grid grid-cols-[80px_1fr] gap-x-4 gap-y-1.5 text-sm">
              <dt class="text-slate-400">{{ t('movieDetail.director') }}</dt>
              <dd class="text-slate-700">{{ movie.director || '-' }}</dd>
              <dt class="text-slate-400">{{ t('movieDetail.cast') }}</dt>
              <dd class="text-slate-700">{{ movie.actors || '-' }}</dd>
              <dt class="text-slate-400">{{ t('movieDetail.score') }}</dt>
              <dd class="text-slate-700">
                {{ movie.avgScore > 0 ? movie.avgScore.toFixed(1) : t('movieDetail.noScore') }}
              </dd>
            </dl>

            <p v-if="movie.intro" class="mt-4 text-sm leading-relaxed text-slate-600">
              {{ movie.intro }}
            </p>
          </div>
        </div>

        <section class="mt-10 border-t border-slate-200 pt-8">
          <h2 class="text-base font-semibold text-slate-900">{{ t('movieDetail.selectSchedule') }}</h2>

          <div class="mt-4 flex gap-2 overflow-x-auto pb-1">
            <button
              v-for="d in dates"
              :key="d.key"
              class="flex shrink-0 flex-col items-center rounded-lg border px-3.5 py-2 transition"
              :class="
                activeDate === d.key
                  ? 'border-brand-600 bg-brand-50 text-brand-700'
                  : 'border-slate-200 bg-white text-slate-600 hover:border-slate-300'
              "
              @click="activeDate = d.key"
            >
              <span class="text-xs">{{ d.label }}</span>
              <span class="mt-0.5 text-sm font-medium">{{ d.day }}</span>
            </button>
          </div>

          <div v-if="scheduleLoading" class="mt-6 text-sm text-slate-400">
            {{ t('common.loading') }}
          </div>

          <div v-else-if="groups.length === 0" class="mt-10 text-center text-sm text-slate-400">
            {{ t('movieDetail.noSchedule') }}
          </div>

          <div v-else class="mt-6 space-y-6">
            <div v-for="g in groups" :key="g.name">
              <div class="flex items-baseline gap-2">
                <h3 class="text-sm font-medium text-slate-900">{{ g.name }}</h3>
                <span class="truncate text-xs text-slate-400">{{ g.address }}</span>
              </div>

              <div class="mt-3 grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
                <RouterLink
                  v-for="s in g.items"
                  :key="s.id"
                  :to="`/schedules/${s.id}/seats`"
                  class="flex items-center justify-between rounded-lg border border-slate-200 bg-white px-4 py-3 transition hover:border-brand-300 hover:shadow-sm"
                >
                  <div>
                    <p class="text-base font-medium text-slate-900">{{ timeText(s.startTime) }}</p>
                    <p class="mt-0.5 text-xs text-slate-500">
                      {{ s.hallName }} · {{ SHOW_TYPE[s.showType] ?? '2D' }}
                    </p>
                  </div>
                  <div class="text-right">
                    <p class="text-sm text-slate-900">¥{{ s.basePrice }}</p>
                    <p class="mt-0.5 text-xs text-slate-400">
                      {{ t('movieDetail.remain', { n: s.availableSeats }) }}
                    </p>
                  </div>
                </RouterLink>
              </div>
            </div>
          </div>
        </section>
      </template>
    </main>
  </div>
</template>
