<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink } from 'vue-router'
import { NInput, NSkeleton } from 'naive-ui'

import { listMovies, type MovieState } from '@/api/movie'
import AppHeader from '@/components/AppHeader.vue'
import type { MovieVO } from '@/types/api'

const { t } = useI18n()

const tabs = computed<{ key: MovieState; label: string }[]>(() => [
  { key: 'showing', label: t('movies.showing') },
  { key: 'upcoming', label: t('movies.upcoming') },
])

const activeTab = ref<MovieState>('showing')
const keyword = ref('')
const movies = ref<MovieVO[]>([])
const loading = ref(true)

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

onMounted(load)
watch(activeTab, load)

let timer = 0
watch(keyword, () => {
  window.clearTimeout(timer)
  timer = window.setTimeout(load, 300)
})
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <AppHeader />

    <main class="mx-auto max-w-5xl px-6 py-8">
      <div class="flex flex-wrap items-center justify-between gap-4">
        <div class="flex items-center gap-1">
          <button
            v-for="tab in tabs"
            :key="tab.key"
            class="rounded-lg px-3 py-1.5 text-sm transition"
            :class="
              activeTab === tab.key
                ? 'bg-slate-900 font-medium text-white'
                : 'text-slate-600 hover:bg-slate-200/70'
            "
            @click="activeTab = tab.key"
          >
            {{ tab.label }}
          </button>
        </div>

        <n-input
          v-model:value="keyword"
          :placeholder="t('movies.searchPlaceholder')"
          clearable
          size="medium"
          class="w-full sm:w-56"
        />
      </div>

      <div v-if="loading" class="mt-8 grid gap-5 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4">
        <div v-for="i in 4" :key="i">
          <n-skeleton height="240px" :sharp="false" />
          <n-skeleton text class="mt-3" />
        </div>
      </div>

      <div v-else-if="movies.length === 0" class="mt-20 text-center text-sm text-slate-400">
        {{ t('movies.empty') }}
      </div>

      <div v-else class="mt-8 grid gap-5 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4">
        <RouterLink
          v-for="m in movies"
          :key="m.id"
          :to="`/movies/${m.id}`"
          class="group overflow-hidden rounded-xl border border-slate-200 bg-white transition hover:-translate-y-0.5 hover:shadow-md"
        >
          <div class="relative aspect-[2/3] bg-slate-100">
            <img
              v-if="m.poster"
              :src="m.poster"
              :alt="m.title"
              class="h-full w-full object-cover"
            />
            <div
              v-else
              class="flex h-full items-center justify-center text-5xl font-semibold text-slate-300"
            >
              {{ m.title.slice(0, 1) }}
            </div>

            <span
              v-if="m.avgScore > 0"
              class="absolute right-2 top-2 rounded bg-black/60 px-1.5 py-0.5 text-xs font-medium text-white"
            >
              {{ m.avgScore.toFixed(1) }}
            </span>
          </div>

          <div class="px-3 py-2.5">
            <p class="truncate text-sm font-medium text-slate-900">{{ m.title }}</p>
            <p class="mt-1 truncate text-xs text-slate-500">
              {{ m.genre }} · {{ m.duration }} {{ t('common.minutes') }}
            </p>
            <p v-if="activeTab === 'upcoming'" class="mt-0.5 text-xs text-brand-600">
              {{ t('movies.releaseOn', { date: m.releaseDate }) }}
            </p>
          </div>
        </RouterLink>
      </div>
    </main>
  </div>
</template>
