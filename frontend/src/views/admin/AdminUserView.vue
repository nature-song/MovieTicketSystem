<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { NButton, NInput, useMessage } from 'naive-ui'

import { listAdminUsers, updateUserStatus, type AdminUserVO } from '@/api/admin/user'

const message = useMessage()
const keyword = ref('')
const rows = ref<AdminUserVO[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const loading = ref(false)

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))

async function load() {
  loading.value = true
  try {
    const data = await listAdminUsers({
      keyword: keyword.value.trim() || undefined,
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

async function toggle(u: AdminUserVO) {
  try {
    await updateUserStatus(u.id, u.status === 1 ? 0 : 1)
    message.success(u.status === 1 ? '已冻结该用户' : '已解冻该用户')
    await load()
  } catch {
    // 错误由请求层提示
  }
}

function dt(v: string) {
  return v.replace('T', ' ').slice(0, 10)
}
</script>

<template>
  <div>
    <div class="flex flex-wrap items-center gap-2">
      <div class="w-56">
        <n-input v-model:value="keyword" placeholder="手机号 / 昵称 / 用户编号" clearable @keyup.enter="search" />
      </div>
      <n-button @click="search">查询</n-button>
    </div>

    <div class="mt-4 overflow-hidden rounded-xl border border-slate-200 bg-white">
      <table class="w-full text-sm">
        <thead class="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
          <tr>
            <th class="px-3 py-3 font-medium">用户编号</th>
            <th class="px-3 py-3 font-medium">手机号</th>
            <th class="px-3 py-3 font-medium">昵称</th>
            <th class="px-3 py-3 font-medium">会员等级</th>
            <th class="px-3 py-3 font-medium">积分</th>
            <th class="px-3 py-3 font-medium">累计消费</th>
            <th class="px-3 py-3 font-medium">注册日期</th>
            <th class="px-3 py-3 font-medium">状态</th>
            <th class="px-3 py-3 text-right font-medium">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-if="loading">
            <td colspan="9" class="px-3 py-10 text-center text-slate-400">加载中…</td>
          </tr>
          <tr v-else-if="rows.length === 0">
            <td colspan="9" class="px-3 py-10 text-center text-slate-400">没有用户</td>
          </tr>
          <tr v-for="u in rows" :key="u.id" class="hover:bg-slate-50/60">
            <td class="px-3 py-2 text-slate-500">{{ u.userNo }}</td>
            <td class="px-3 py-2 text-slate-700">{{ u.phone }}</td>
            <td class="px-3 py-2 font-medium text-slate-900">{{ u.nickname }}</td>
            <td class="px-3 py-2 text-slate-500">{{ u.levelName || '-' }}</td>
            <td class="px-3 py-2 text-slate-500">{{ u.points }}</td>
            <td class="px-3 py-2 text-slate-500">¥{{ u.totalConsume }}</td>
            <td class="px-3 py-2 text-slate-400">{{ dt(u.createdAt) }}</td>
            <td class="px-3 py-2">
              <span
                class="rounded-full px-2 py-0.5 text-xs"
                :class="u.status === 1 ? 'bg-emerald-50 text-emerald-600' : 'bg-slate-100 text-slate-500'"
              >
                {{ u.status === 1 ? '正常' : '已冻结' }}
              </span>
            </td>
            <td class="px-3 py-2 text-right">
              <button
                class="text-xs hover:underline"
                :class="u.status === 1 ? 'text-amber-600' : 'text-emerald-600'"
                @click="toggle(u)"
              >
                {{ u.status === 1 ? '冻结' : '解冻' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="mt-3 flex items-center justify-between text-xs text-slate-500">
      <span>共 {{ total }} 人</span>
      <div class="flex items-center gap-2">
        <button class="rounded border border-slate-200 px-2 py-1 disabled:opacity-40" :disabled="page <= 1" @click="page--; load()">上一页</button>
        <span>{{ page }} / {{ totalPages }}</span>
        <button class="rounded border border-slate-200 px-2 py-1 disabled:opacity-40" :disabled="page >= totalPages" @click="page++; load()">下一页</button>
      </div>
    </div>
  </div>
</template>
