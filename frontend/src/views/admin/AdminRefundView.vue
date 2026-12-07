<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { NButton, NModal, NRadio, NRadioGroup, NSelect, useMessage } from 'naive-ui'

import { auditRefund, listAdminRefunds, type AdminRefundVO } from '@/api/admin/refund'

const message = useMessage()

const statusFilter = ref(0)
const rows = ref<AdminRefundVO[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const loading = ref(false)

const statusOptions = [
  { label: '待审核', value: 0 },
  { label: '全部', value: -1 },
  { label: '已通过', value: 1 },
  { label: '已驳回', value: 2 },
]
const STATUS_TEXT: Record<number, string> = { 0: '待审核', 1: '已通过', 2: '已驳回' }
const STATUS_CLS: Record<number, string> = {
  0: 'bg-amber-50 text-amber-600',
  1: 'bg-emerald-50 text-emerald-600',
  2: 'bg-slate-100 text-slate-500',
}

async function load() {
  loading.value = true
  try {
    const data = await listAdminRefunds({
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

function dt(v: string | null) {
  return v ? v.replace('T', ' ').slice(5, 16) : '-'
}

/* ---------------- 审核 ---------------- */
const auditShow = ref(false)
const auditSaving = ref(false)
const auditTarget = ref<AdminRefundVO | null>(null)
const auditResult = ref(1)
const auditRemark = ref('')

function openAudit(r: AdminRefundVO) {
  auditTarget.value = r
  auditResult.value = 1
  auditRemark.value = ''
  auditShow.value = true
}

async function submitAudit() {
  if (!auditTarget.value) {
    return
  }
  auditSaving.value = true
  try {
    await auditRefund(auditTarget.value.id, auditResult.value, auditRemark.value)
    message.success(auditResult.value === 1 ? '已通过退票，座位已释放' : '已驳回退票申请')
    auditShow.value = false
    await load()
  } catch {
    // 错误由请求层提示
  } finally {
    auditSaving.value = false
  }
}
</script>

<template>
  <div>
    <div class="flex flex-wrap items-center gap-2">
      <div class="w-32">
        <n-select v-model:value="statusFilter" :options="statusOptions" @update:value="search" />
      </div>
      <n-button @click="search">刷新</n-button>
      <span class="text-xs text-slate-400">
        审核通过后由存储过程在数据库事务内完成订单退款、座位释放与优惠券积分退回
      </span>
    </div>

    <div class="mt-4 overflow-hidden rounded-xl border border-slate-200 bg-white">
      <table class="w-full text-sm">
        <thead class="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
          <tr>
            <th class="px-3 py-3 font-medium">退票单号</th>
            <th class="px-3 py-3 font-medium">订单号</th>
            <th class="px-3 py-3 font-medium">用户</th>
            <th class="px-3 py-3 font-medium">影片 / 场次</th>
            <th class="px-3 py-3 font-medium">退款金额</th>
            <th class="px-3 py-3 font-medium">申请原因</th>
            <th class="px-3 py-3 font-medium">状态</th>
            <th class="px-3 py-3 text-right font-medium">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-if="loading">
            <td colspan="8" class="px-3 py-10 text-center text-slate-400">加载中…</td>
          </tr>
          <tr v-else-if="rows.length === 0">
            <td colspan="8" class="px-3 py-10 text-center text-slate-400">没有退票申请</td>
          </tr>
          <tr v-for="r in rows" :key="r.id" class="hover:bg-slate-50/60">
            <td class="px-3 py-2 text-slate-500">{{ r.refundNo }}</td>
            <td class="px-3 py-2 text-slate-500">{{ r.orderNo }}</td>
            <td class="px-3 py-2 text-slate-600">{{ r.userPhone }}</td>
            <td class="px-3 py-2">
              <span class="text-slate-900">{{ r.movieTitle }}</span>
              <span class="ml-1 text-xs text-slate-400">{{ dt(r.startTime) }}</span>
            </td>
            <td class="px-3 py-2 text-slate-700">¥{{ r.refundAmount }}</td>
            <td class="px-3 py-2 max-w-[160px] truncate text-slate-500" :title="r.reason">{{ r.reason }}</td>
            <td class="px-3 py-2">
              <span class="rounded-full px-2 py-0.5 text-xs" :class="STATUS_CLS[r.status]">
                {{ STATUS_TEXT[r.status] }}
              </span>
            </td>
            <td class="px-3 py-2 text-right">
              <button
                v-if="r.status === 0"
                class="text-xs text-brand-600 hover:underline"
                @click="openAudit(r)"
              >
                审核
              </button>
              <span v-else class="text-xs text-slate-400">{{ r.auditAdminName || '-' }}</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <p class="mt-2 text-xs text-slate-400">共 {{ total }} 条</p>

    <n-modal v-model:show="auditShow" preset="card" class="max-w-[440px]" title="退票审核">
      <div v-if="auditTarget" class="space-y-4">
        <div class="rounded-lg bg-slate-50 px-4 py-3 text-sm">
          <p class="text-slate-900">{{ auditTarget.movieTitle }}</p>
          <p class="mt-1 text-xs text-slate-500">
            {{ auditTarget.cinemaName }} · {{ auditTarget.hallName }} ·
            {{ dt(auditTarget.startTime) }}
          </p>
          <p class="mt-1 text-xs text-slate-500">
            用户 {{ auditTarget.userPhone }} · 退款 ¥{{ auditTarget.refundAmount }}
          </p>
          <p class="mt-1 text-xs text-slate-500">原因：{{ auditTarget.reason }}</p>
        </div>

        <div>
          <p class="text-sm text-slate-500">审核结果</p>
          <n-radio-group v-model:value="auditResult" class="mt-2">
            <n-radio :value="1">通过，同意退款</n-radio>
            <n-radio :value="2">驳回</n-radio>
          </n-radio-group>
        </div>

        <div>
          <p class="text-sm text-slate-500">审核意见</p>
          <textarea
            v-model="auditRemark"
            rows="3"
            placeholder="选填，驳回时建议说明原因"
            class="mt-2 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          ></textarea>
        </div>
      </div>

      <template #footer>
        <div class="flex justify-end gap-2">
          <n-button @click="auditShow = false">取消</n-button>
          <n-button type="primary" :loading="auditSaving" @click="submitAudit">提交审核</n-button>
        </div>
      </template>
    </n-modal>
  </div>
</template>
