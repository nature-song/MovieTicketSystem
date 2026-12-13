<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink } from 'vue-router'
import { NInput, NSkeleton } from 'naive-ui'

import { listPublicCinemas, type PublicCinema } from '@/api/cinema'
import { useCityStore } from '@/stores/city'
import { listMovies, type MovieState } from '@/api/movie'
import AppHeader from '@/components/AppHeader.vue'
import type { MovieVO } from '@/types/api'

const { t } = useI18n()
const cityStore = useCityStore()

const tabs = computed<{ key: MovieState; label: string }[]>(() => [
  { key: 'showing', label: t('movies.showing') },
  { key: 'upcoming', label: t('movies.upcoming') },
])

const activeTab = ref<MovieState>('showing')
const keyword = ref('')
const movies = ref<MovieVO[]>([])
const cinemas = ref<PublicCinema[]>([])
const loading = ref(true)

/** 主视觉轮播：优先有海报、评分高的前四部 */
const heroList = computed<MovieVO[]>(() => {
  if (movies.value.length === 0) {
    return []
  }
  const withPoster = movies.value.filter((m) => m.poster)
  const pool = withPoster.length >= 2 ? withPoster : movies.value
  return [...pool].sort((a, b) => (b.avgScore ?? 0) - (a.avgScore ?? 0)).slice(0, 4)
})

const heroIndex = ref(0)
const featured = computed<MovieVO | null>(() => heroList.value[heroIndex.value] ?? null)

let heroTimer = 0

function restartHeroTimer() {
  window.clearInterval(heroTimer)
  if (heroList.value.length <= 1) {
    return
  }
  heroTimer = window.setInterval(() => {
    heroIndex.value = (heroIndex.value + 1) % heroList.value.length
  }, 5000)
}

function goHero(delta: number) {
  const len = heroList.value.length
  if (len === 0) {
    return
  }
  heroIndex.value = (heroIndex.value + delta + len) % len
  restartHeroTimer()
}

function selectHero(i: number) {
  heroIndex.value = i
  restartHeroTimer()
}

const fallbackClass = (m: MovieVO) => `poster-fallback-${m.id % 6}`

async function load() {
  loading.value = true
  try {
    const data = await listMovies({
      state: activeTab.value,
      keyword: keyword.value.trim() || undefined,
      page: 1,
      size: 50,
    })
    movies.value = data.records
  } catch {
    movies.value = []
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await load()
  restartHeroTimer()
  await loadCinemas()
})

async function loadCinemas() {
  try {
    cinemas.value = await listPublicCinemas(cityStore.city || undefined)
  } catch {
    cinemas.value = []
  }
}

onBeforeUnmount(() => window.clearInterval(heroTimer))
watch(activeTab, async () => {
  await load()
  heroIndex.value = 0
  restartHeroTimer()
})

watch(() => cityStore.city, loadCinemas)

let timer = 0
watch(keyword, () => {
  window.clearTimeout(timer)
  timer = window.setTimeout(load, 300)
})

function scoreText(v: number | null) {
  return v && v > 0 ? v.toFixed(1) : ''
}
</script>

<template>
  <div class="min-h-screen bg-[#f5f6f8]">
    <AppHeader />

    <!-- 主视觉 -->
    <section class="relative overflow-hidden bg-ink-900 text-white">
      <div class="hero-glow absolute inset-0"></div>
      <div class="relative mx-auto max-w-6xl px-6 py-12">
        <div v-if="featured" class="flex flex-col items-start gap-10 lg:flex-row lg:items-center">
          <div :key="featured.id" class="max-w-xl flex-1 transition-opacity duration-500">
            <span
              class="inline-flex items-center gap-1.5 rounded-full bg-accent-500/15 px-3 py-1 text-xs font-medium text-accent-400"
            >
              <span class="h-1.5 w-1.5 rounded-full bg-accent-500"></span>
              {{ t('movies.showing') }}
            </span>

            <h1 class="mt-4 text-4xl font-bold tracking-tight lg:text-5xl">
              {{ featured.title }}
            </h1>

            <div class="mt-4 flex items-center gap-4 text-sm text-white/70">
              <span v-if="featured.avgScore > 0" class="flex items-baseline gap-1.5">
                <span class="text-2xl font-semibold text-accent-400">
                  {{ scoreText(featured.avgScore) }}
                </span>
                <span class="text-white/40">/ 5.0</span>
              </span>
              <span v-else class="text-white/40">{{ t('movies.noScore') }}</span>
              <span class="h-3 w-px bg-white/20"></span>
              <span>{{ featured.genre }}</span>
              <span class="h-3 w-px bg-white/20"></span>
              <span>{{ featured.duration }} {{ t('common.minutes') }}</span>
            </div>

            <p class="mt-5 line-clamp-2 max-w-lg text-sm leading-relaxed text-white/55">
              {{ featured.intro }}
            </p>

            <div class="mt-7 flex items-center gap-3">
              <RouterLink
                :to="`/movies/${featured.id}`"
                class="inline-flex items-center gap-2 rounded-full bg-accent-500 px-7 py-3 text-sm font-semibold text-white shadow-[0_6px_20px_rgba(255,95,22,0.35)] transition hover:bg-accent-600"
              >
                {{ t('movies.bookNow') }}
                <svg class="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                  <path d="M5 12h14M13 6l6 6-6 6" />
                </svg>
              </RouterLink>
              <span class="text-xs text-white/40">{{ featured.releaseDate }} 上映</span>
            </div>
          </div>

          <div class="relative shrink-0 transition duration-500">
            <img
              v-if="featured.poster"
              :src="featured.poster"
              :alt="featured.title"
              class="h-[330px] w-[220px] rounded-2xl object-cover shadow-[0_20px_60px_rgba(0,0,0,0.55)] ring-1 ring-white/10"
            />
            <div
              v-else
              class="poster-fallback flex h-[330px] w-[220px] items-center justify-center rounded-2xl text-6xl font-bold text-white/25 shadow-[0_20px_60px_rgba(0,0,0,0.55)] ring-1 ring-white/10"
            >
              {{ featured.title.slice(0, 1) }}
            </div>
          </div>
        </div>

        <div v-else class="py-16 text-center text-sm text-white/40">
          {{ t('common.loading') }}
        </div>

        <!-- 轮播控件 -->
        <div v-if="heroList.length > 1" class="mt-8 flex items-center gap-3">
          <button
            class="flex h-8 w-8 items-center justify-center rounded-full border border-white/20 text-white/60 transition hover:border-white/50 hover:text-white"
            aria-label="上一部"
            @click="goHero(-1)"
          >
            ‹
          </button>

          <div class="flex items-center gap-2">
            <button
              v-for="(m, i) in heroList"
              :key="m.id"
              class="h-1.5 rounded-full transition-all"
              :class="i === heroIndex ? 'w-6 bg-accent-500' : 'w-1.5 bg-white/30 hover:bg-white/60'"
              :aria-label="m.title"
              @click="selectHero(i)"
            ></button>
          </div>

          <button
            class="flex h-8 w-8 items-center justify-center rounded-full border border-white/20 text-white/60 transition hover:border-white/50 hover:text-white"
            aria-label="下一部"
            @click="goHero(1)"
          >
            ›
          </button>
        </div>
      </div>
    </section>

    <!-- 影片列表 -->
    <main class="mx-auto max-w-6xl px-6 py-10">
      <div class="flex flex-wrap items-center justify-between gap-4">
        <div class="flex items-center gap-2">
          <button
            v-for="tab in tabs"
            :key="tab.key"
            class="rounded-full px-5 py-2 text-sm transition"
            :class="
              activeTab === tab.key
                ? 'bg-ink-900 font-medium text-white'
                : 'bg-white text-slate-600 hover:bg-slate-100'
            "
            @click="activeTab = tab.key"
          >
            {{ tab.label }}
          </button>
        </div>

        <div class="w-full sm:w-64">
          <n-input
            v-model:value="keyword"
            :placeholder="t('movies.searchPlaceholder')"
            clearable
            round
          />
        </div>
      </div>

      <div v-if="loading" class="mt-8 grid grid-cols-2 gap-6 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5">
        <div v-for="i in 5" :key="i">
          <n-skeleton height="300px" :sharp="false" />
          <n-skeleton text class="mt-3" />
        </div>
      </div>

      <div v-else-if="movies.length === 0" class="mt-24 text-center text-sm text-slate-400">
        {{ t('movies.empty') }}
      </div>

      <div v-else class="mt-8 grid grid-cols-2 gap-6 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5">
        <RouterLink v-for="m in movies" :key="m.id" :to="`/movies/${m.id}`" class="group block">
          <div
            class="relative aspect-[2/3] overflow-hidden rounded-xl bg-slate-200 shadow-sm ring-1 ring-black/5 transition duration-300 group-hover:-translate-y-1 group-hover:shadow-xl"
          >
            <img
              v-if="m.poster"
              :src="m.poster"
              :alt="m.title"
              class="h-full w-full object-cover"
              loading="lazy"
            />
            <div
              v-else
              class="flex h-full w-full items-center justify-center"
              :class="fallbackClass(m)"
            >
              <span class="px-4 text-center text-lg font-semibold leading-snug text-white/70">
                {{ m.title }}
              </span>
            </div>

            <div
              class="absolute inset-x-0 bottom-0 h-20 bg-gradient-to-t from-black/75 to-transparent"
            ></div>

            <span
              v-if="m.avgScore > 0"
              class="absolute bottom-2.5 left-2.5 text-lg font-bold text-accent-400"
            >
              {{ scoreText(m.avgScore) }}
            </span>
            <span
              v-else-if="activeTab === 'upcoming'"
              class="absolute bottom-2.5 left-2.5 rounded bg-white/15 px-1.5 py-0.5 text-[11px] text-white/85 backdrop-blur"
            >
              {{ m.releaseDate }}
            </span>

            <div
              class="absolute inset-0 flex items-center justify-center bg-black/45 opacity-0 transition duration-300 group-hover:opacity-100"
            >
              <span
                class="rounded-full bg-accent-500 px-6 py-2 text-sm font-medium text-white shadow-lg"
              >
                {{ activeTab === 'showing' ? t('movies.bookNow') : t('movies.upcoming') }}
              </span>
            </div>
          </div>

          <h3
            class="mt-3 truncate text-[15px] font-medium text-slate-900 transition group-hover:text-accent-600"
          >
            {{ m.title }}
          </h3>
          <p class="mt-1 truncate text-xs text-slate-500">
            {{ m.genre }} · {{ m.duration }} {{ t('common.minutes') }}
          </p>
        </RouterLink>
      </div>
    </main>

    <!-- 领券横幅 -->
    <section class="mx-auto max-w-6xl px-6">
      <RouterLink
        to="/snacks"
        class="flex items-center justify-between rounded-2xl bg-ink-900 px-7 py-5 text-white shadow-[0_10px_30px_rgba(17,24,39,0.25)] transition hover:bg-ink-800"
      >
        <div>
          <p class="text-base font-semibold">买点小食</p>
          <p class="mt-1 text-xs text-white/70">爆米花、可乐、双人套餐，支付后凭取货码到店领取</p>
        </div>
        <span class="rounded-full bg-white/15 px-5 py-2 text-sm font-medium backdrop-blur">
          去点单 →
        </span>
      </RouterLink>

      <RouterLink
        to="/coupons"
        class="flex items-center justify-between rounded-2xl bg-gradient-to-r from-accent-500 to-accent-600 px-7 py-5 text-white shadow-[0_10px_30px_rgba(255,95,22,0.25)] transition hover:from-accent-600 hover:to-accent-700"
      >
        <div>
          <p class="text-base font-semibold">领券中心 · 购票更划算</p>
          <p class="mt-1 text-xs text-white/80">满减券、折扣券限量发放，下单时可直接抵扣</p>
        </div>
        <span class="rounded-full bg-white/20 px-5 py-2 text-sm font-medium backdrop-blur">
          立即领取 →
        </span>
      </RouterLink>
    </section>

    <!-- 影院信息 -->
    <section v-if="cinemas.length > 0" class="mx-auto mt-10 max-w-6xl px-6">
      <div class="flex items-baseline justify-between">
        <h2 class="text-base font-semibold text-slate-900">门店信息</h2>
        <span class="text-xs text-slate-400">{{ cityStore.city || '全部城市' }} · {{ cinemas.length }} 家门店</span>
      </div>

      <div class="mt-4 grid gap-3 sm:grid-cols-3">
        <div
          v-for="cin in cinemas"
          :key="cin.id"
          class="rounded-xl border border-slate-200 bg-white px-5 py-4 transition hover:border-accent-200 hover:shadow-sm"
        >
          <p class="text-sm font-semibold text-slate-900">{{ cin.name }}</p>
          <p class="mt-1.5 line-clamp-1 text-xs text-slate-500">{{ cin.address || '—' }}</p>
          <div class="mt-3 flex items-center justify-between text-[11px] text-slate-400">
            <span>营业 {{ (cin.openTime || '09:00').slice(0, 5) }} - {{ (cin.closeTime || '23:00').slice(0, 5) }}</span>
            <span v-if="cin.phone">{{ cin.phone }}</span>
          </div>
        </div>
      </div>
    </section>

    <!-- 页脚 -->
    <footer class="mt-8 border-t border-slate-200 bg-white">
      <div class="mx-auto flex max-w-6xl flex-col gap-2 px-6 py-8 text-xs text-slate-400 sm:flex-row sm:items-center sm:justify-between">
        <p class="text-slate-500">{{ t('app.name') }} · {{ t('app.tagline') }}</p>
        <div class="flex items-center gap-4">
          <RouterLink to="/orders" class="transition hover:text-slate-600">{{ t('nav.myOrders') }}</RouterLink>
          <RouterLink to="/snacks" class="transition hover:text-slate-600">卖品</RouterLink>
        </div>
      </div>
    </footer>
  </div>
</template>
