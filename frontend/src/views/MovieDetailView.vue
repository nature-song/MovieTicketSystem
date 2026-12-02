<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { NSkeleton } from 'naive-ui'

import { getMovie } from '@/api/movie'
import AppHeader from '@/components/AppHeader.vue'
import type { MovieVO } from '@/types/api'

const route = useRoute()
const movie = ref<MovieVO | null>(null)
const loading = ref(true)

onMounted(async () => {
  try {
    movie.value = await getMovie(route.params.id as string)
  } catch {
    movie.value = null
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <AppHeader />

    <main class="mx-auto max-w-4xl px-6 py-8">
      <RouterLink to="/" class="text-sm text-slate-500 hover:text-slate-900">
        ← 返回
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
        影片不存在或已下映
      </div>

      <div v-else class="mt-6 flex flex-col gap-8 sm:flex-row">
        <div class="w-full max-w-[200px] shrink-0 overflow-hidden rounded-xl bg-slate-100">
          <img
            v-if="movie.poster"
            :src="movie.poster"
            :alt="movie.title"
            class="h-full w-full object-cover"
          />
          <div
            v-else
            class="flex aspect-[2/3] items-center justify-center text-6xl font-semibold text-slate-300"
          >
            {{ movie.title.slice(0, 1) }}
          </div>
        </div>

        <div class="min-w-0 flex-1">
          <h1 class="text-2xl font-semibold text-slate-900">{{ movie.title }}</h1>
          <p class="mt-2 text-sm text-slate-500">
            {{ movie.genre }} · {{ movie.duration }} 分钟
            <span v-if="movie.releaseDate"> · {{ movie.releaseDate }} 上映</span>
          </p>

          <dl class="mt-6 grid grid-cols-[64px_1fr] gap-x-4 gap-y-2 text-sm">
            <dt class="text-slate-400">导演</dt>
            <dd class="text-slate-700">{{ movie.director || '暂无' }}</dd>
            <dt class="text-slate-400">主演</dt>
            <dd class="text-slate-700">{{ movie.actors || '暂无' }}</dd>
            <dt class="text-slate-400">制片国家</dt>
            <dd class="text-slate-700">{{ movie.country || '暂无' }}</dd>
            <dt class="text-slate-400">语言</dt>
            <dd class="text-slate-700">{{ movie.language || '暂无' }}</dd>
            <dt class="text-slate-400">评分</dt>
            <dd class="text-slate-700">
              {{ movie.avgScore > 0 ? movie.avgScore.toFixed(1) : '暂无评分' }}
            </dd>
          </dl>

          <p v-if="movie.intro" class="mt-6 text-sm leading-relaxed text-slate-600">
            {{ movie.intro }}
          </p>
        </div>
      </div>
    </main>
  </div>
</template>
