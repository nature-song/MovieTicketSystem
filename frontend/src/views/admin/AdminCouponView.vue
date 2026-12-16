<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { NButton, NInputNumber, NModal, NSelect, useMessage } from 'naive-ui'

import {
  createAdminCoupon,
  listAdminCoupons,
  updateAdminCoupon,
  updateAdminCouponStatus,
  type AdminCouponVO,
  type CouponSavePayload,
} from '@/api/admin/coupon'
import { listAdminMovies } from '@/api/admin/movie'
import type { MovieVO } from '@/types/api'

const message = useMessage()

const rows = ref<AdminCouponVO[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const keyword = ref('')
const statusFilter = ref(-1)
const loading = ref(false)
const movies = ref<MovieVO[]>([])

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))
const statusOptions = [
  { label: '全部状态', value: -1 },
  { label: '上架中', value: 1 },
  { label: '已下架', value: 0 },
]
const typeOptions = [
  { label: '满减券（满 X 减 Y）', value: 1 },
  { label: '折扣券（X 折）', value: 2 },
  { label: '立减券（无门槛减 Y）', value: 3 },
]
const scopeOptions = [
  { label: '全场通用', value: 0 },
  { label: '指定影片', value: 1 },
]
const movieOptions = computed(() =>
  movies.value.map((m) => ({ label: m.title, value: m.id })),
)

const STATE_TEXT: Record<number, string> = { 0: '未开始', 1: '进行中', 2: '已结束', 3: '已停发' }
const STATE_CLS: Record<number, string> = {
  0: 'bg-sky-50 text-sky-600',
  1: 'bg-emerald-50 text-emerald-600',
  2: 'bg-slate-100 text-slate-500',
  3: 'bg-amber-50 text-amber-600',
}

async function load() {
  loading.value = true
  try {
    const data = await listAdminCoupons({
      keyword: keyword.value.trim() || undefined,
      status: statusFilter.value < 0 ? undefined : statusFilter.value,
      page: page.value,
      size: pageSize,
    })
    rows.value = data.records || []
    total.value = data.total || 0
  } catch {
    rows.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

async function loadMovies() {
  try {
    const data = await listAdminMovies({ page: 1, size: 100 })
    movies.value = data.records || []
  } catch {
    movies.value = []
  }
}

onMounted(async () => {
  await Promise.all([load(), loadMovies()])
})

function search() {
  page.value = 1
  load()
}

function resetFilter() {
  keyword.value = ''
  statusFilter.value = -1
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

/* ---------------- 展示格式 ---------------- */

function money(v: number | null | undefined) {
  return Number(v ?? 0)
    .toFixed(2)
    .replace(/\.00$/, '')
    .replace(/(\.\d)0$/, '$1')
}

function zhe(rate: number | null | undefined) {
  return Number((Number(rate ?? 0) * 10).toFixed(1))
}

function valueText(c: AdminCouponVO) {
  if (c.couponType === 1) {
    return `满 ${money(c.minAmount)} 减 ${money(c.faceValue)}`
  }
  if (c.couponType === 2) {
    return `${zhe(c.discountRate)} 折${Number(c.minAmount) > 0 ? ` · 满 ${money(c.minAmount)} 可用` : ' · 无门槛'}`
  }
  return `立减 ${money(c.faceValue)} 元`
}

function scopeText(c: AdminCouponVO) {
  if (c.scopeType !== 1) {
    return '全场通用'
  }
  return c.movieTitle ? `仅《${c.movieTitle}》` : '指定影片'
}

function fmtTime(v: string) {
  return v ? v.replace('T', ' ').slice(0, 16) : '-'
}

/* ---------------- 新建 / 编辑 ---------------- */

const modalShow = ref(false)
const editing = ref<AdminCouponVO | null>(null)
const saving = ref(false)

const form = reactive({
  name: '',
  couponType: 1 as number,
  faceValue: 10 as number | null,
  discountZhe: 9 as number | null,
  minAmount: 50 as number | null,
  validStart: '',
  validEnd: '',
  totalQty: 100 as number | null,
  scopeType: 0 as number,
  movieId: null as number | null,
  status: 1,
})

const isEdit = computed(() => editing.value !== null)
const claimed = computed(() => editing.value?.claimedCount ?? 0)
/** 已有人领取后，券的核心权益字段锁定，只能改名称、延长有效期、追加发行量 */
const rightsLocked = computed(() => isEdit.value && claimed.value > 0)

function pad(n: number) {
  return String(n).padStart(2, '0')
}

function toInput(v: string | null | undefined) {
  return v ? v.replace(' ', 'T').slice(0, 16) : ''
}

function localInput(d: Date) {
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}

function openCreate() {
  editing.value = null
  const now = new Date()
  const end = new Date(now)
  end.setMonth(end.getMonth() + 1)
  end.setHours(23, 59, 0, 0)
  Object.assign(form, {
    name: '',
    couponType: 1,
    faceValue: 10,
    discountZhe: 9,
    minAmount: 50,
    validStart: localInput(now),
    validEnd: localInput(end),
    totalQty: 100,
    scopeType: 0,
    movieId: null,
    status: 1,
  })
  modalShow.value = true
}

function openEdit(c: AdminCouponVO) {
  editing.value = c
  Object.assign(form, {
    name: c.name,
    couponType: c.couponType,
    faceValue: c.faceValue == null ? null : Number(c.faceValue),
    discountZhe: c.discountRate == null ? 9 : Number((Number(c.discountRate) * 10).toFixed(1)),
    minAmount: c.minAmount == null ? 0 : Number(c.minAmount),
    validStart: toInput(c.validStart),
    validEnd: toInput(c.validEnd),
    totalQty: c.totalQty,
    scopeType: c.scopeType,
    movieId: c.movieId,
    status: c.status,
  })
  modalShow.value = true
}

function buildPayload(): CouponSavePayload {
  const type = form.couponType
  return {
    name: form.name.trim(),
    couponType: type,
    faceValue: type === 2 ? 0 : Number(form.faceValue ?? 0),
    discountRate: type === 2 ? Number((Number(form.discountZhe ?? 0) / 10).toFixed(2)) : null,
    minAmount: type === 2 ? Number(form.minAmount ?? 0) : type === 1 ? Number(form.minAmount ?? 0) : 0,
    validStart: form.validStart.length === 16 ? `${form.validStart}:00` : form.validStart,
    validEnd: form.validEnd.length === 16 ? `${form.validEnd}:00` : form.validEnd,
    totalQty: Number(form.totalQty ?? 0),
    scopeType: form.scopeType,
    movieId: form.scopeType === 1 ? form.movieId : null,
    status: form.status,
  }
}

async function save() {
  if (!form.name.trim()) {
    message.warning('请输入优惠券名称')
    return
  }
  if (!form.validStart || !form.validEnd) {
    message.warning('请选择有效期')
    return
  }
  if (form.validEnd <= form.validStart) {
    message.warning('有效期结束时间必须晚于开始时间')
    return
  }
  if (form.couponType === 1) {
    if (!form.faceValue || form.faceValue <= 0) {
      message.warning('请填写大于 0 的满减金额')
      return
    }
    if (!form.minAmount || form.minAmount <= 0) {
      message.warning('满减券请填写大于 0 的使用门槛')
      return
    }
    if (form.faceValue > form.minAmount) {
      message.warning('满减金额不能大于使用门槛')
      return
    }
  } else if (form.couponType === 2) {
    if (!form.discountZhe || form.discountZhe < 0.1 || form.discountZhe > 9.9) {
      message.warning('折扣请填写 0.1 ~ 9.9 折之间的值')
      return
    }
  } else if (!form.faceValue || form.faceValue <= 0) {
    message.warning('请填写大于 0 的立减金额')
    return
  }
  if (!form.totalQty || form.totalQty < 1) {
    message.warning('发行总量至少为 1')
    return
  }
  if (form.scopeType === 1 && !form.movieId) {
    message.warning('请选择指定影片')
    return
  }
  if (isEdit.value && claimed.value > 0 && Number(form.totalQty) < claimed.value) {
    message.warning(`发行总量不能少于已领取的 ${claimed.value} 张`)
    return
  }

  saving.value = true
  try {
    const payload = buildPayload()
    if (isEdit.value && editing.value) {
      await updateAdminCoupon(editing.value.id, payload)
      message.success('优惠券已更新')
    } else {
      await createAdminCoupon(payload)
      message.success(form.status === 1 ? '优惠券已创建并上架' : '优惠券已创建（暂未上架）')
    }
    modalShow.value = false
    await load()
  } catch {
    // 错误提示由请求层统一处理
  } finally {
    saving.value = false
  }
}

/* ---------------- 上架 / 下架 ---------------- */

const togglingId = ref<number | null>(null)

async function toggleStatus(c: AdminCouponVO) {
  const next = c.status === 1 ? 0 : 1
  if (next === 1 && c.state === 2) {
    message.warning('该券已超过有效期，不能重新上架')
    return
  }
  togglingId.value = c.id
  try {
    await updateAdminCouponStatus(c.id, next)
    message.success(
      next === 1
        ? '已上架，用户可在领券中心领取'
        : '已下架，用户将无法领取（已领取的券仍可继续使用）',
    )
    await load()
  } catch {
    // 错误提示由请求层统一处理
  } finally {
    togglingId.value = null
  }
}
</script>

<template>
  <div>
    <div class="flex items-start justify-between">
      <div>
        <h2 class="text-base font-semibold text-slate-900">优惠券管理</h2>
        <p class="mt-1 text-xs text-slate-400">
          上架中的券会出现在观众端「领券中心」；下架不影响已领取的券使用。已被领取的券不可修改权益字段。
        </p>
      </div>
      <n-button type="primary" @click="openCreate">新建优惠券</n-button>
    </div>

    <!-- 筛选 -->
    <div class="mt-4 flex flex-wrap items-center gap-2">
      <input
        v-model="keyword"
        placeholder="搜索券名称或编号"
        class="w-56 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm outline-none focus:border-brand-500"
        @keyup.enter="search"
      />
      <div class="w-32">
        <n-select v-model:value="statusFilter" :options="statusOptions" @update:value="search" />
      </div>
      <n-button size="small" type="primary" @click="search">查询</n-button>
      <n-button size="small" @click="resetFilter">重置</n-button>
    </div>

    <!-- 列表 -->
    <div class="mt-3 overflow-hidden rounded-xl border border-slate-200 bg-white">
      <table class="w-full text-sm">
        <thead class="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
          <tr>
            <th class="px-3 py-2 font-medium">优惠券</th>
            <th class="px-3 py-2 font-medium">优惠内容</th>
            <th class="px-3 py-2 font-medium">适用范围</th>
            <th class="px-3 py-2 font-medium">有效期</th>
            <th class="px-3 py-2 font-medium">发行 / 领取 / 使用</th>
            <th class="px-3 py-2 font-medium">已核销优惠</th>
            <th class="px-3 py-2 font-medium">状态</th>
            <th class="px-3 py-2 text-right font-medium">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-if="loading">
            <td colspan="8" class="px-3 py-8 text-center text-xs text-slate-400">加载中…</td>
          </tr>
          <tr v-else-if="rows.length === 0">
            <td colspan="8" class="px-3 py-8 text-center text-xs text-slate-400">
              暂无优惠券，点右上角「新建优惠券」创建
            </td>
          </tr>
          <tr v-for="c in rows" :key="c.id" class="hover:bg-slate-50/60">
            <td class="px-3 py-2">
              <p class="font-medium text-slate-900">{{ c.name }}</p>
              <p class="mt-0.5 text-[11px] text-slate-400">{{ c.couponNo }}</p>
            </td>
            <td class="px-3 py-2 text-slate-700">{{ valueText(c) }}</td>
            <td class="px-3 py-2 text-slate-500">{{ scopeText(c) }}</td>
            <td class="px-3 py-2 text-xs text-slate-500">
              <p>{{ fmtTime(c.validStart) }}</p>
              <p class="text-slate-400">至 {{ fmtTime(c.validEnd) }}</p>
            </td>
            <td class="px-3 py-2 text-xs text-slate-500">
              <p>
                <span class="font-medium text-slate-700">{{ c.claimedCount }}</span>
                / {{ c.totalQty }} 已领
                <span class="ml-1 text-slate-400">剩余 {{ c.remainQty }}</span>
              </p>
              <p class="mt-0.5">已用 {{ c.usedCount }} · 未用 {{ c.unusedCount }} · 过期 {{ c.expiredCount }}</p>
            </td>
            <td class="px-3 py-2 text-xs text-slate-500">
              <p class="font-medium text-slate-700">¥{{ money(c.discountTotal) }}</p>
              <p class="mt-0.5 text-slate-400">{{ c.orderCount }} 笔订单</p>
            </td>
            <td class="px-3 py-2">
              <span
                class="rounded-full px-2 py-0.5 text-xs"
                :class="STATE_CLS[c.state]"
              >
                {{ STATE_TEXT[c.state] }}
              </span>
            </td>
            <td class="px-3 py-2 text-right">
              <button class="text-xs text-brand-600 hover:underline" @click="openEdit(c)">编辑</button>
              <button
                class="ml-3 text-xs hover:underline"
                :class="c.status === 1 ? 'text-amber-600' : 'text-emerald-600'"
                :disabled="togglingId === c.id"
                @click="toggleStatus(c)"
              >
                {{ togglingId === c.id ? '处理中' : c.status === 1 ? '下架' : '上架' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 分页 -->
    <div class="mt-3 flex items-center justify-between text-xs text-slate-500">
      <span>共 {{ total }} 张券模板</span>
      <div class="flex items-center gap-2">
        <button
          class="rounded border border-slate-200 px-2 py-1 disabled:opacity-40"
          :disabled="page <= 1"
          @click="changePage(-1)"
        >
          上一页
        </button>
        <span>{{ page }} / {{ totalPages }}</span>
        <button
          class="rounded border border-slate-200 px-2 py-1 disabled:opacity-40"
          :disabled="page >= totalPages"
          @click="changePage(1)"
        >
          下一页
        </button>
      </div>
    </div>

    <!-- 新建 / 编辑弹窗 -->
    <n-modal v-model:show="modalShow" preset="card" class="max-w-[560px]" :title="isEdit ? '编辑优惠券' : '新建优惠券'">
      <div class="space-y-3.5">
        <div class="rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-500">
          满减券：满 X 减 Y；折扣券：打折（9 折 = 0.9）；立减券：无门槛直接减。
          <span v-if="rightsLocked" class="mt-1 block text-amber-600">
            该券已有 {{ claimed }} 人领取，券类型、面额、门槛、适用范围与开始时间已锁定，只能改名称、延长结束时间和追加发行量。
          </span>
        </div>

        <label class="block space-y-1 text-sm">
          <span class="text-slate-500">券名称</span>
          <input
            v-model="form.name"
            maxlength="50"
            placeholder="例如：周末观影满 60 减 15"
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>

        <div class="grid grid-cols-2 gap-3">
          <label class="block space-y-1 text-sm">
            <span class="text-slate-500">券类型</span>
            <n-select v-model:value="form.couponType" :options="typeOptions" :disabled="rightsLocked" />
          </label>
          <label v-if="form.couponType === 2" class="block space-y-1 text-sm">
            <span class="text-slate-500">折扣（0.1 ~ 9.9 折）</span>
            <n-input-number
              v-model:value="form.discountZhe"
              :min="0.1"
              :max="9.9"
              :step="0.1"
              :precision="1"
              :disabled="rightsLocked"
              class="w-full"
            />
          </label>
          <label v-else class="block space-y-1 text-sm">
            <span class="text-slate-500">{{ form.couponType === 1 ? '减免金额（元）' : '立减金额（元）' }}</span>
            <n-input-number
              v-model:value="form.faceValue"
              :min="0.01"
              :step="1"
              :precision="2"
              :disabled="rightsLocked"
              class="w-full"
            />
          </label>
        </div>

        <div class="grid grid-cols-2 gap-3">
          <label v-if="form.couponType !== 3" class="block space-y-1 text-sm">
            <span class="text-slate-500">
              使用门槛（{{ form.couponType === 1 ? '满多少元可用，必填' : '满多少元可用，0 为无门槛' }}）
            </span>
            <n-input-number
              v-model:value="form.minAmount"
              :min="0"
              :step="10"
              :precision="2"
              :disabled="rightsLocked"
              class="w-full"
            />
          </label>
          <label class="block space-y-1 text-sm">
            <span class="text-slate-500">发行总量（张）</span>
            <n-input-number
              v-model:value="form.totalQty"
              :min="1"
              :max="1000000"
              :step="100"
              class="w-full"
            />
          </label>
        </div>

        <div class="grid grid-cols-2 gap-3">
          <label class="block space-y-1 text-sm">
            <span class="text-slate-500">适用范围</span>
            <n-select v-model:value="form.scopeType" :options="scopeOptions" :disabled="rightsLocked" />
          </label>
          <label v-if="form.scopeType === 1" class="block space-y-1 text-sm">
            <span class="text-slate-500">指定影片</span>
            <n-select
              v-model:value="form.movieId"
              :options="movieOptions"
              filterable
              placeholder="选择影片"
              :disabled="rightsLocked"
            />
          </label>
        </div>

        <div class="grid grid-cols-2 gap-3">
          <label class="block space-y-1 text-sm">
            <span class="text-slate-500">开始时间</span>
            <input
              v-model="form.validStart"
              type="datetime-local"
              :disabled="rightsLocked"
              class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500 disabled:bg-slate-100 disabled:text-slate-400"
            />
          </label>
          <label class="block space-y-1 text-sm">
            <span class="text-slate-500">结束时间</span>
            <input
              v-model="form.validEnd"
              type="datetime-local"
              class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
            />
          </label>
        </div>

        <label v-if="!isEdit" class="flex items-center gap-2 text-sm">
          <input v-model="form.status" type="checkbox" :true-value="1" :false-value="0" />
          <span class="text-slate-600">创建后立即上架（不勾选则保存为下架状态，稍后手动上架）</span>
        </label>
      </div>

      <template #footer>
        <div class="flex justify-end gap-2">
          <n-button @click="modalShow = false">取消</n-button>
          <n-button type="primary" :loading="saving" @click="save">
            {{ isEdit ? '保存修改' : '创建优惠券' }}
          </n-button>
        </div>
      </template>
    </n-modal>
  </div>
</template>
