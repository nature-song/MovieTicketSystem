<script setup lang="ts">
import { computed, nextTick, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { NSkeleton } from 'naive-ui'

import { getMemberProgress } from '@/api/member'
import { getOrderCounts } from '@/api/order'
import AppHeader from '@/components/AppHeader.vue'
import { useUserStore } from '@/stores/user'
import type { MemberProgressVO, OrderStatusCountVO } from '@/types/api'

const store = useUserStore()
const loading = ref(true)
const progress = ref<MemberProgressVO | null>(null)
const counts = ref<OrderStatusCountVO[]>([])

/** 进度条宽度，挂载后再赋值以触发过渡动画 */
const barWidth = ref(0)

const ORDER_ENTRIES: { label: string; status: number }[] = [
  { label: '待支付', status: 0 },
  { label: '已支付', status: 1 },
  { label: '已完成', status: 2 },
  { label: '退款中', status: 4 },
]

function countOf(status: number) {
  return counts.value.find((c) => c.status === status)?.total ?? 0
}

onMounted(async () => {
  try {
    const [, p, c] = await Promise.all([
      store.fetchMe(),
      getMemberProgress(),
      getOrderCounts(),
    ])
    progress.value = p
    counts.value = c
    await nextTick()
    // 稍作延迟，让宽度从 0 过渡到目标值
    window.setTimeout(() => {
      barWidth.value = Math.round((p.progress ?? 0) * 1000) / 10
    }, 120)
  } catch {
    // 错误由请求层提示
  } finally {
    loading.value = false
  }
})

const basic = computed(() => [
  { label: '昵称', value: store.user?.nickname ?? '-' },
  { label: '手机号', value: store.user?.phone ?? '-' },
  { label: '用户编号', value: store.user?.userNo ?? '-' },
])
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <AppHeader />

    <main class="mx-auto max-w-3xl px-6 py-8">
      <h1 class="text-lg font-semibold text-slate-900">个人设置</h1>

      <div v-if="loading" class="mt-6 space-y-3">
        <n-skeleton height="150px" :sharp="false" />
        <n-skeleton height="100px" :sharp="false" />
      </div>

      <template v-else>
        <!-- 会员卡片 -->
        <section
          v-if="progress"
          class="mt-6 rounded-2xl bg-gradient-to-br from-brand-600 to-brand-800 p-6 text-white"
        >
          <div class="flex items-start justify-between">
            <div>
              <p class="text-xs text-white/60">当前等级</p>
              <p class="mt-1 text-xl font-semibold">{{ progress.currentLevel.levelName }}</p>
            </div>
            <div class="text-right">
              <p class="text-xs text-white/60">可用积分</p>
              <p class="mt-1 text-xl font-semibold">{{ store.user?.points ?? 0 }}</p>
            </div>
          </div>

          <div class="mt-6">
            <div class="flex items-baseline justify-between text-xs text-white/70">
              <span>累计消费 ¥{{ progress.totalConsume }}</span>
              <span v-if="progress.nextLevel">
                距 {{ progress.nextLevel.levelName }}还差 ¥{{ progress.remainingAmount }}
              </span>
              <span v-else>已达最高等级</span>
            </div>

            <div class="mt-2 h-2 overflow-hidden rounded-full bg-white/20">
              <div
                class="h-full rounded-full bg-white transition-all duration-1000 ease-out"
                :style="{ width: barWidth + '%' }"
              ></div>
            </div>

            <div class="mt-1.5 flex justify-between text-[11px] text-white/50">
              <span>¥{{ progress.currentThreshold }}</span>
              <span v-if="progress.nextThreshold !== null">¥{{ progress.nextThreshold }}</span>
            </div>
          </div>

          <div class="mt-5 flex gap-6 border-t border-white/15 pt-4 text-xs text-white/70">
            <span>购票折扣 {{ (progress.currentLevel.discountRate * 10).toFixed(1) }} 折</span>
            <span>积分倍率 {{ progress.currentLevel.pointRate }} 倍</span>
            <span>{{ progress.nextLevel ? `下一等级 ${progress.nextLevel.levelName}` : '已是最高等级' }}</span>
          </div>
        </section>

        <!-- 我的订单快捷入口 -->
        <section class="mt-8">
          <div class="flex items-center justify-between">
            <h2 class="text-sm font-medium text-slate-500">我的订单</h2>
            <RouterLink to="/orders" class="text-xs text-brand-600 hover:underline">
              查看全部
            </RouterLink>
          </div>

          <div
            class="mt-3 grid grid-cols-4 gap-px overflow-hidden rounded-xl border border-slate-200 bg-slate-200"
          >
            <RouterLink
              v-for="e in ORDER_ENTRIES"
              :key="e.label"
              :to="`/orders?status=${e.status}`"
              class="bg-white px-3 py-4 text-center transition hover:bg-slate-50"
            >
              <p class="text-lg font-semibold" :class="countOf(e.status) > 0 ? 'text-slate-900' : 'text-slate-300'">
                {{ countOf(e.status) }}
              </p>
              <p class="mt-0.5 text-xs text-slate-500">{{ e.label }}</p>
            </RouterLink>
          </div>
        </section>

        <!-- 基本资料 -->
        <section class="mt-8">
          <h2 class="text-sm font-medium text-slate-500">基本资料</h2>
          <div
            class="mt-3 grid grid-cols-1 gap-px overflow-hidden rounded-xl border border-slate-200 bg-slate-200 sm:grid-cols-2"
          >
            <div v-for="it in basic" :key="it.label" class="bg-white px-5 py-4">
              <p class="text-xs text-slate-400">{{ it.label }}</p>
              <p class="mt-1 text-sm text-slate-900">{{ it.value }}</p>
            </div>
            <div v-if="basic.length % 2 === 1" class="hidden bg-white sm:block"></div>
          </div>
        </section>
      </template>
    </main>
  </div>
</template>
