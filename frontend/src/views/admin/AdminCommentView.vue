<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { NButton, NSelect, useMessage } from 'naive-ui'

import { listAdminComments, updateCommentStatus, type AdminCommentVO } from '@/api/admin/comment'

const message = useMessage()
const statusFilter = ref(0)
const rows = ref<AdminCommentVO[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const loading = ref(false)

const statusOptions = [
  { label: '待审核', value: 0 },
  { label: '全部', value: -1 },
  { label: '已通过', value: 1 },
  { label: '已拒绝', value: 2 },
]
const STATUS_TEXT: Record<number, string> = { 0: '待审核', 1: '已通过', 2: '已拒绝' }
const STATUS_CLS: Record<number, string> = {
  0: 'bg-amber-50 text-amber-600',
  1: 'bg-emerald-50 text-emerald-600',
  2: 'bg-slate-100 text-slate-500',
}

async function load() {
  loading.value = true
  try {
    const data = await listAdminComments({
      status: statusFilter.value < 0 ? undefined : statusFilter.value,
      page: page.value,
      size: pageSize,
    })
    rows.value = data.records
    total.value = data.total
  } catch {
    rows.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

onMounted(load)

function search() {
  page.value = 1
  load()
}

async function setStatus(c: AdminCommentVO, status: number) {
  try {
    await updateCommentStatus(c.id, status)
    message.success(status === 1 ? '已通过，影片评分同步更新' : '已拒绝')
    await load()
  } catch {
    // 错误由请求层提示
  }
}

function dt(v: string) {
  return v.replace('T', ' ').slice(0, 16)
}
</script>

<template>
  <div>
    <div class="flex flex-wrap items-center gap-2">
      <div class="w-32">
        <n-select v-model:value="statusFilter" :options="statusOptions" @update:value="search" />
      </div>
      <n-button @click="search">刷新</n-button>
      <span class="text-xs text-slate-400">审核结果会触发影片评分与评论数的重算</span>
    </div>

    <div class="mt-4 overflow-hidden rounded-xl border border-slate-200 bg-white">
      <table class="w-full text-sm">
        <thead class="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
          <tr>
            <th class="px-3 py-3 font-medium">用户</th>
            <th class="px-3 py-3 font-medium">影片</th>
            <th class="px-3 py-3 font-medium">评分</th>
            <th class="px-3 py-3 font-medium">内容</th>
            <th class="px-3 py-3 font-medium">时间</th>
            <th class="px-3 py-3 font-medium">状态</th>
            <th class="px-3 py-3 text-right font-medium">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-if="loading">
            <td colspan="7" class="px-3 py-10 text-center text-slate-400">加载中…</td>
          </tr>
          <tr v-else-if="rows.length === 0">
            <td colspan="7" class="px-3 py-10 text-center text-slate-400">没有评论</td>
          </tr>
          <tr v-for="c in rows" :key="c.id" class="hover:bg-slate-50/60">
            <td class="px-3 py-2 text-slate-700">{{ c.userNickname }}</td>
            <td class="px-3 py-2 text-slate-600">{{ c.movieTitle }}</td>
            <td class="px-3 py-2 text-amber-600">{{ c.score }} 分</td>
            <td class="max-w-[320px] px-3 py-2 text-slate-600">
              <p class="truncate" :title="c.content">{{ c.content }}</p>
            </td>
            <td class="whitespace-nowrap px-3 py-2 text-slate-400">{{ dt(c.createdAt) }}</td>
            <td class="px-3 py-2">
              <span class="rounded-full px-2 py-0.5 text-xs" :class="STATUS_CLS[c.status]">
                {{ STATUS_TEXT[c.status] }}
              </span>
            </td>
            <td class="px-3 py-2 text-right">
              <template v-if="c.status === 0">
                <button class="text-xs text-emerald-600 hover:underline" @click="setStatus(c, 1)">通过</button>
                <button class="ml-3 text-xs text-slate-500 hover:underline" @click="setStatus(c, 2)">拒绝</button>
              </template>
              <span v-else class="text-xs text-slate-300">已处理</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <p class="mt-2 text-xs text-slate-400">共 {{ total }} 条</p>
  </div>
</template>
