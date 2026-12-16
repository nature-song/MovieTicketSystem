<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { listAdminLogs, type AdminLogVO } from '@/api/admin/log'

const rows = ref<AdminLogVO[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const loading = ref(false)

const OP_TEXT: Record<string, string> = {
  MOVIE_CREATE: '新增影片',
  MOVIE_UPDATE: '编辑影片',
  MOVIE_STATUS: '影片上下架',
  MOVIE_RELEASE: '立即上映',
  MOVIE_POSTER: '上传海报',
  CINEMA_CREATE: '新增影院',
  CINEMA_UPDATE: '编辑影院',
  CINEMA_STATUS: '影院启停',
  HALL_CREATE: '新增影厅',
  HALL_UPDATE: '编辑影厅',
  HALL_STATUS: '影厅启停',
  SCHEDULE_CREATE: '添加场次',
  SCHEDULE_BATCH: '批量排片',
  SCHEDULE_AUTO: '智能排片',
  SCHEDULE_PRICE: '场次改价',
  SCHEDULE_STATUS: '场次停售',
  ORDER_CANCEL: '代客取消订单',
  ORDER_VERIFY: '核销取票码',
  REFUND_AUDIT: '退票审核',
  CONCESSION_PRODUCT: '编辑卖品',
  CONCESSION_VERIFY: '核销卖品订单',
  COUPON_CREATE: '新建优惠券',
  COUPON_UPDATE: '编辑优惠券',
  COUPON_STATUS: '优惠券上下架',
  ADMIN_CREATE: '新增管理员',
  ADMIN_STATUS: '管理员启停',
  ADMIN_PASSWORD: '重置管理员密码',
}

async function load() {
  loading.value = true
  try {
    const data = await listAdminLogs({ page: page.value, size: pageSize })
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

function dt(v: string) {
  return v.replace('T', ' ').slice(0, 19)
}

function changePage(delta: number) {
  const next = page.value + delta
  if (next < 1 || (next - 1) * pageSize >= total.value) {
    return
  }
  page.value = next
  load()
}
</script>

<template>
  <div>
    <div class="overflow-hidden rounded-xl border border-slate-200 bg-white">
      <table class="w-full text-sm">
        <thead class="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
          <tr>
            <th class="px-3 py-3 font-medium">时间</th>
            <th class="px-3 py-3 font-medium">管理员</th>
            <th class="px-3 py-3 font-medium">操作</th>
            <th class="px-3 py-3 font-medium">对象</th>
            <th class="px-3 py-3 font-medium">内容</th>
            <th class="px-3 py-3 font-medium">IP</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-if="loading">
            <td colspan="6" class="px-3 py-10 text-center text-slate-400">加载中…</td>
          </tr>
          <tr v-else-if="rows.length === 0">
            <td colspan="6" class="px-3 py-10 text-center text-slate-400">暂无操作记录</td>
          </tr>
          <tr v-for="log in rows" :key="log.id" class="hover:bg-slate-50/60">
            <td class="whitespace-nowrap px-3 py-2 text-slate-500">{{ dt(log.createdAt) }}</td>
            <td class="px-3 py-2 text-slate-700">{{ log.adminName || '-' }}</td>
            <td class="px-3 py-2">
              <span class="rounded bg-slate-100 px-2 py-0.5 text-xs text-slate-600">
                {{ OP_TEXT[log.opType] || log.opType }}
              </span>
            </td>
            <td class="px-3 py-2 text-slate-600">{{ log.target }}</td>
            <td class="max-w-[380px] truncate px-3 py-2 text-slate-500" :title="log.content">
              {{ log.content }}
            </td>
            <td class="px-3 py-2 text-slate-400">{{ log.ip || '-' }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="mt-3 flex items-center justify-between text-xs text-slate-500">
      <span>共 {{ total }} 条</span>
      <div class="flex items-center gap-2">
        <button class="rounded border border-slate-200 px-2 py-1 disabled:opacity-40" :disabled="page <= 1" @click="changePage(-1)">上一页</button>
        <span>{{ page }}</span>
        <button class="rounded border border-slate-200 px-2 py-1 disabled:opacity-40" :disabled="page * pageSize >= total" @click="changePage(1)">下一页</button>
      </div>
    </div>
  </div>
</template>
