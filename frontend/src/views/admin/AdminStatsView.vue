<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import * as echarts from 'echarts'

import {
  getAttendance,
  getBoxOfficeTrend,
  getMovieBoxOffice,
  type AttendanceItem,
} from '@/api/admin/stats'

const days = ref(30)
const loading = ref(false)
const trendRef = ref<HTMLDivElement | null>(null)
const movieRef = ref<HTMLDivElement | null>(null)
const attendance = ref<AttendanceItem[]>([])
const sessionCount = ref(0)
const avgRate = ref(0)

let trendChart: echarts.ECharts | null = null
let movieChart: echarts.ECharts | null = null

async function load() {
  loading.value = true
  try {
    const [trend, movies, attend] = await Promise.all([
      getBoxOfficeTrend(days.value),
      getMovieBoxOffice(days.value),
      getAttendance(days.value),
    ])
    attendance.value = attend.items
    sessionCount.value = attend.sessionCount
    avgRate.value = attend.avgRate

    if (trendRef.value) {
      if (!trendChart) {
        trendChart = echarts.init(trendRef.value)
      }
      trendChart.setOption({
        tooltip: { trigger: 'axis' },
        grid: { left: 50, right: 24, top: 32, bottom: 40 },
        xAxis: {
          type: 'category',
          data: trend.map((t) => t.showDate.slice(5)),
          axisLine: { lineStyle: { color: '#e2e8f0' } },
          axisLabel: { color: '#94a3b8' },
        },
        yAxis: {
          type: 'value',
          splitLine: { lineStyle: { color: '#f1f5f9' } },
          axisLabel: { color: '#94a3b8' },
        },
        series: [
          {
            name: '票房',
            type: 'line',
            smooth: true,
            symbolSize: 6,
            data: trend.map((t) => t.boxOffice),
            itemStyle: { color: '#4f46e5' },
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(79,70,229,0.25)' },
                { offset: 1, color: 'rgba(79,70,229,0.02)' },
              ]),
            },
          },
        ],
      })
      trendChart.resize()
    }

    if (movieRef.value) {
      if (!movieChart) {
        movieChart = echarts.init(movieRef.value)
      }
      const top = movies.slice(0, 8).reverse()
      movieChart.setOption({
        tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
        grid: { left: 90, right: 32, top: 16, bottom: 24 },
        xAxis: {
          type: 'value',
          splitLine: { lineStyle: { color: '#f1f5f9' } },
          axisLabel: { color: '#94a3b8' },
        },
        yAxis: {
          type: 'category',
          data: top.map((m) => m.movieTitle),
          axisLine: { lineStyle: { color: '#e2e8f0' } },
          axisLabel: { color: '#64748b' },
        },
        series: [
          {
            type: 'bar',
            barWidth: 14,
            data: top.map((m) => m.boxOffice),
            itemStyle: { color: '#6366f1', borderRadius: [0, 4, 4, 0] },
          },
        ],
      })
      movieChart.resize()
    }
  } catch {
    // 错误由请求层提示
  } finally {
    loading.value = false
  }
}

function onResize() {
  trendChart?.resize()
  movieChart?.resize()
}

onMounted(() => {
  void load()
  window.addEventListener('resize', onResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', onResize)
  trendChart?.dispose()
  movieChart?.dispose()
})
</script>

<template>
  <div>
    <div class="flex items-center gap-3">
      <span class="text-sm text-slate-500">统计范围</span>
      <div class="flex gap-1">
        <button
          v-for="d in [7, 30, 90]"
          :key="d"
          class="rounded-lg px-3 py-1.5 text-sm transition"
          :class="days === d ? 'bg-slate-900 text-white' : 'bg-white text-slate-600 hover:bg-slate-100'"
          @click="days = d; load()"
        >
          近 {{ d }} 天
        </button>
      </div>
      <span v-if="loading" class="text-xs text-slate-400">加载中…</span>
    </div>

    <section class="mt-4 rounded-xl border border-slate-200 bg-white p-5">
      <h2 class="text-sm font-medium text-slate-900">每日票房趋势</h2>
      <div ref="trendRef" class="mt-3 h-[300px] w-full"></div>
    </section>

    <section class="mt-4 rounded-xl border border-slate-200 bg-white p-5">
      <h2 class="text-sm font-medium text-slate-900">影片票房排行</h2>
      <div ref="movieRef" class="mt-3 h-[280px] w-full"></div>
    </section>

    <section class="mt-4 rounded-xl border border-slate-200 bg-white p-5">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <h2 class="text-sm font-medium text-slate-900">上座率排行</h2>
        <div class="flex items-center gap-6 text-xs text-slate-500">
          <span>统计场次 <b class="ml-1 text-slate-900">{{ sessionCount }}</b></span>
          <span>平均上座率 <b class="ml-1 text-slate-900">{{ avgRate }}%</b></span>
        </div>
      </div>

      <div class="mt-4 overflow-hidden rounded-lg border border-slate-100">
        <table class="w-full text-sm">
          <thead class="bg-slate-50 text-left text-xs text-slate-500">
            <tr>
              <th class="px-3 py-2 font-medium">影片</th>
              <th class="px-3 py-2 font-medium">影厅</th>
              <th class="px-3 py-2 font-medium">场次</th>
              <th class="px-3 py-2 font-medium">售出 / 总座位</th>
              <th class="px-3 py-2 font-medium">上座率</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100">
            <tr v-if="attendance.length === 0">
              <td colspan="5" class="px-3 py-8 text-center text-xs text-slate-400">区间内暂无场次</td>
            </tr>
            <tr v-for="a in attendance.slice(0, 10)" :key="a.scheduleId" class="hover:bg-slate-50/60">
              <td class="px-3 py-2 font-medium text-slate-900">{{ a.movieTitle }}</td>
              <td class="px-3 py-2 text-slate-500">{{ a.hallName }}</td>
              <td class="px-3 py-2 text-slate-500">
                {{ a.showDate }} {{ String(a.startTime).slice(11, 16) }}
              </td>
              <td class="px-3 py-2 text-slate-500">{{ a.seatSold }} / {{ a.seatTotal }}</td>
              <td class="px-3 py-2">
                <div class="flex items-center gap-2">
                  <div class="h-1.5 w-24 overflow-hidden rounded-full bg-slate-100">
                    <div
                      class="h-full rounded-full bg-brand-500"
                      :style="{ width: Math.min(a.attendanceRate * 4, 100) + '%' }"
                    ></div>
                  </div>
                  <span class="text-xs text-slate-600">{{ a.attendanceRate }}%</span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </div>
</template>
