<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { NButton, NInput, NModal, NSelect, useMessage } from 'naive-ui'

import { listCinemas } from '@/api/admin/cinema'
import {
  cancelAdminOrder,
  listAdminOrders,
  verifyAdminOrder,
  type AdminOrderVO,
} from '@/api/admin/order'
import { useAdminStore } from '@/stores/admin'
import type { CinemaVO } from '@/types/admin'

const message = useMessage()
const store = useAdminStore()
const isSuper = computed(() => store.admin?.role === 2)

const cinemas = ref<CinemaVO[]>([])
const cinemaId = ref<number | null>(null)
const orderNo = ref('')
const phone = ref('')
const statusFilter = ref(-1)
const startDate = ref('')
const endDate = ref('')

const rows = ref<AdminOrderVO[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const loading = ref(false)

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))
const cinemaOptions = computed(() => cinemas.value.map((c) => ({ label: c.name, value: c.id })))
const statusOptions = [
  { label: '全部状态', value: -1 },
  { label: '待支付', value: 0 },
  { label: '已支付', value: 1 },
  { label: '已完成', value: 2 },
  { label: '已取消', value: 3 },
  { label: '退款中', value: 4 },
  { label: '已退款', value: 5 },
]
const STATUS_TEXT: Record<number, string> = {
  0: '待支付',
  1: '已支付',
  2: '已完成',
  3: '已取消',
  4: '退款中',
  5: '已退款',
}
const STATUS_CLS: Record<number, string> = {
  0: 'bg-amber-50 text-amber-600',
  1: 'bg-emerald-50 text-emerald-600',
  2: 'bg-slate-100 text-slate-600',
  3: 'bg-slate-100 text-slate-500',
  4: 'bg-orange-50 text-orange-600',
  5: 'bg-slate-100 text-slate-500',
}

async function loadCinemas() {
  try {
    cinemas.value = await listCinemas()
  } catch {
    cinemas.value = []
  }
}

async function load() {
  loading.value = true
  try {
    const data = await listAdminOrders({
      orderNo: orderNo.value.trim() || undefined,
      phone: phone.value.trim() || undefined,
      cinemaId: cinemaId.value ?? undefined,
      status: statusFilter.value < 0 ? undefined : statusFilter.value,
      startDate: startDate.value || undefined,
      endDate: endDate.value || undefined,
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

onMounted(async () => {
  await loadCinemas()
  await load()
})

function search() {
  page.value = 1
  load()
}

function changePage(delta: number) {
  const next = page.value + delta
  if (next < 1 || next > totalPages.value) {
    return
  }
  page.value = next
  load()
}

function dt(v: string | null) {
  return v ? v.replace('T', ' ').slice(5, 16) : '-'
}

/* ---------------- 详情 ---------------- */
const detailShow = ref(false)
const detail = ref<AdminOrderVO | null>(null)

function openDetail(o: AdminOrderVO) {
  detail.value = o
  detailShow.value = true
}

async function handleCancel(o: AdminOrderVO) {
  try {
    await cancelAdminOrder(o.id)
    message.success('订单已取消，座位已释放')
    await load()
  } catch {
    // 错误由请求层提示
  }
}

async function handleVerify(o: AdminOrderVO) {
  try {
    await verifyAdminOrder(o.id)
    message.success('核销成功，订单已完成')
    await load()
  } catch {
    // 错误由请求层提示
  }
}
</script>

<template>
  <div>
    <div class="flex flex-wrap items-center gap-2">
      <div class="w-40">
        <n-input v-model:value="orderNo" placeholder="订单号" clearable @keyup.enter="search" />
      </div>
      <div class="w-36">
        <n-input v-model:value="phone" placeholder="手机号" clearable @keyup.enter="search" />
      </div>
      <div v-if="isSuper" class="w-44">
        <n-select v-model:value="cinemaId" :options="cinemaOptions" clearable placeholder="全部影院" />
      </div>
      <div class="w-32">
        <n-select v-model:value="statusFilter" :options="statusOptions" />
      </div>
      <input
        v-model="startDate"
        type="date"
        class="rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
      />
      <span class="text-xs text-slate-400">至</span>
      <input
        v-model="endDate"
        type="date"
        class="rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
      />
      <n-button @click="search">查询</n-button>
    </div>

    <div class="mt-4 overflow-hidden rounded-xl border border-slate-200 bg-white">
      <table class="w-full text-sm">
        <thead class="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
          <tr>
            <th class="px-3 py-3 font-medium">订单号</th>
            <th class="px-3 py-3 font-medium">用户</th>
            <th class="px-3 py-3 font-medium">影片</th>
            <th class="px-3 py-3 font-medium">影院 / 影厅</th>
            <th class="px-3 py-3 font-medium">场次</th>
            <th class="px-3 py-3 font-medium">张数</th>
            <th class="px-3 py-3 font-medium">金额</th>
            <th class="px-3 py-3 font-medium">状态</th>
            <th class="px-3 py-3 text-right font-medium">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-if="loading">
            <td colspan="9" class="px-3 py-10 text-center text-slate-400">加载中…</td>
          </tr>
          <tr v-else-if="rows.length === 0">
            <td colspan="9" class="px-3 py-10 text-center text-slate-400">没有符合条件的订单</td>
          </tr>
          <tr v-for="o in rows" :key="o.id" class="hover:bg-slate-50/60">
            <td class="px-3 py-2 text-slate-500">{{ o.orderNo }}</td>
            <td class="px-3 py-2 text-slate-600">{{ o.userPhone }}</td>
            <td class="px-3 py-2 font-medium text-slate-900">{{ o.movieTitle }}</td>
            <td class="px-3 py-2 text-slate-500">{{ o.cinemaName }} · {{ o.hallName }}</td>
            <td class="px-3 py-2 text-slate-500">{{ dt(o.startTime) }}</td>
            <td class="px-3 py-2 text-slate-500">{{ o.ticketCount }}</td>
            <td class="px-3 py-2 text-slate-700">¥{{ o.payAmount }}</td>
            <td class="px-3 py-2">
              <span class="rounded-full px-2 py-0.5 text-xs" :class="STATUS_CLS[o.status]">
                {{ STATUS_TEXT[o.status] }}
              </span>
            </td>
            <td class="px-3 py-2 text-right">
              <button class="text-xs text-brand-600 hover:underline" @click="openDetail(o)">详情</button>
              <button
                v-if="o.status === 0"
                class="ml-3 text-xs text-amber-600 hover:underline"
                @click="handleCancel(o)"
              >
                取消
              </button>
              <button
                v-if="o.status === 1"
                class="ml-3 text-xs text-emerald-600 hover:underline"
                @click="handleVerify(o)"
              >
                核销
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="mt-3 flex items-center justify-between text-xs text-slate-500">
      <span>共 {{ total }} 笔</span>
      <div class="flex items-center gap-2">
        <button class="rounded border border-slate-200 px-2 py-1 disabled:opacity-40" :disabled="page <= 1" @click="changePage(-1)">上一页</button>
        <span>{{ page }} / {{ totalPages }}</span>
        <button class="rounded border border-slate-200 px-2 py-1 disabled:opacity-40" :disabled="page >= totalPages" @click="changePage(1)">下一页</button>
      </div>
    </div>

    <n-modal v-model:show="detailShow" preset="card" class="max-w-[480px]" title="订单详情">
      <dl v-if="detail" class="grid grid-cols-[96px_1fr] gap-y-2 text-sm">
        <dt class="text-slate-400">订单号</dt>
        <dd class="text-slate-700">{{ detail.orderNo }}</dd>
        <dt class="text-slate-400">用户</dt>
        <dd class="text-slate-700">{{ detail.userNickname }} / {{ detail.userPhone }}</dd>
        <dt class="text-slate-400">影片</dt>
        <dd class="text-slate-700">{{ detail.movieTitle }}</dd>
        <dt class="text-slate-400">影院影厅</dt>
        <dd class="text-slate-700">{{ detail.cinemaName }} · {{ detail.hallName }}</dd>
        <dt class="text-slate-400">场次</dt>
        <dd class="text-slate-700">{{ detail.showDate }} {{ dt(detail.startTime) }}</dd>
        <dt class="text-slate-400">张数</dt>
        <dd class="text-slate-700">{{ detail.ticketCount }} 张</dd>
        <dt class="text-slate-400">金额</dt>
        <dd class="text-slate-700">票面 ¥{{ detail.totalAmount }} / 实付 ¥{{ detail.payAmount }}</dd>
        <dt class="text-slate-400">取票码</dt>
        <dd class="tracking-wider text-slate-700">{{ detail.pickupCode || '-' }}</dd>
        <dt class="text-slate-400">状态</dt>
        <dd class="text-slate-700">{{ STATUS_TEXT[detail.status] }}</dd>
        <dt class="text-slate-400">下单时间</dt>
        <dd class="text-slate-700">{{ detail.createdAt.replace('T', ' ').slice(0, 16) }}</dd>
        <dt class="text-slate-400">支付时间</dt>
        <dd class="text-slate-700">{{ detail.payTime ? detail.payTime.replace('T', ' ').slice(0, 16) : '-' }}</dd>
      </dl>
    </n-modal>
  </div>
</template>
