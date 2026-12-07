<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { NButton, NInput, NInputNumber, NModal, NSelect, useMessage } from 'naive-ui'

import { listCinemas } from '@/api/admin/cinema'
import {
  createHall,
  listHalls,
  updateHall,
  updateHallStatus,
  type HallSavePayload,
} from '@/api/admin/hall'
import { useAdminStore } from '@/stores/admin'
import type { CinemaVO, HallVO } from '@/types/admin'

const message = useMessage()
const store = useAdminStore()
const isSuper = computed(() => store.admin?.role === 2)

const cinemas = ref<CinemaVO[]>([])
const cinemaId = ref<number | null>(null)
const rows = ref<HallVO[]>([])
const loading = ref(false)

const cinemaOptions = computed(() =>
  cinemas.value.map((c) => ({ label: c.name, value: c.id })),
)

const HALL_TYPE: Record<number, string> = { 1: '普通厅', 2: 'IMAX 厅', 3: '3D 厅', 4: '情侣厅' }
const typeOptions = Object.entries(HALL_TYPE).map(([value, label]) => ({
  label,
  value: Number(value),
}))

async function loadCinemas() {
  try {
    cinemas.value = await listCinemas()
    if (cinemas.value.length > 0 && cinemaId.value === null) {
      cinemaId.value = cinemas.value[0].id
    }
  } catch {
    cinemas.value = []
  }
}

async function load() {
  loading.value = true
  try {
    rows.value = await listHalls(cinemaId.value ?? undefined)
  } catch {
    rows.value = []
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await loadCinemas()
  await load()
})

/* ---------------- 弹窗 ---------------- */
const showModal = ref(false)
const editingId = ref<number | null>(null)
const saving = ref(false)

const form = reactive({
  name: '',
  hallType: 1,
  rowCount: 10,
  colCount: 12,
  coupleRows: '',
  accessibleRows: '',
})

function openCreate() {
  editingId.value = null
  Object.assign(form, {
    name: '',
    hallType: 1,
    rowCount: 10,
    colCount: 12,
    coupleRows: '',
    accessibleRows: '',
  })
  showModal.value = true
}

function openEdit(h: HallVO) {
  editingId.value = h.id
  Object.assign(form, {
    name: h.name,
    hallType: h.hallType,
    rowCount: h.rowCount,
    colCount: h.colCount,
    coupleRows: '',
    accessibleRows: '',
  })
  showModal.value = true
}

/** "1,6" -> [1,6] */
function parseRows(text: string): number[] {
  return text
    .split(/[,，\s]+/)
    .map((s) => Number(s.trim()))
    .filter((n) => Number.isInteger(n) && n > 0)
}

async function save() {
  if (!form.name.trim()) {
    message.warning('请输入影厅名称')
    return
  }
  saving.value = true
  try {
    const payload: HallSavePayload = {
      cinemaId: cinemaId.value ?? undefined,
      name: form.name,
      hallType: form.hallType,
      rowCount: form.rowCount,
      colCount: form.colCount,
      coupleRows: parseRows(form.coupleRows),
      accessibleRows: parseRows(form.accessibleRows),
    }
    if (editingId.value) {
      await updateHall(editingId.value, payload)
      message.success('影厅已更新')
    } else {
      await createHall(payload)
      message.success('影厅已创建，座位已生成')
    }
    showModal.value = false
    await load()
  } catch {
    // 错误由请求层提示
  } finally {
    saving.value = false
  }
}

async function toggleStatus(h: HallVO) {
  try {
    await updateHallStatus(h.id, h.status === 1 ? 0 : 1)
    message.success(h.status === 1 ? '已停用' : '已启用')
    await load()
  } catch {
    // 错误由请求层提示
  }
}

async function changeCinema(value: number) {
  cinemaId.value = value
  await load()
}
</script>

<template>
  <div>
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div class="flex items-center gap-2">
        <span class="text-sm text-slate-500">影院</span>
        <div class="w-56">
          <n-select
            :value="cinemaId"
            :options="cinemaOptions"
            :disabled="!isSuper && cinemas.length <= 1"
            @update:value="changeCinema"
          />
        </div>
      </div>
      <n-button type="primary" @click="openCreate">新增影厅</n-button>
    </div>

    <div class="mt-4 overflow-hidden rounded-xl border border-slate-200 bg-white">
      <table class="w-full text-sm">
        <thead class="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
          <tr>
            <th class="px-4 py-3 font-medium">厅号</th>
            <th class="px-4 py-3 font-medium">名称</th>
            <th class="px-4 py-3 font-medium">类型</th>
            <th class="px-4 py-3 font-medium">布局</th>
            <th class="px-4 py-3 font-medium">座位数</th>
            <th class="px-4 py-3 font-medium">状态</th>
            <th class="px-4 py-3 text-right font-medium">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-if="loading">
            <td colspan="7" class="px-4 py-10 text-center text-slate-400">加载中…</td>
          </tr>
          <tr v-else-if="rows.length === 0">
            <td colspan="7" class="px-4 py-10 text-center text-slate-400">该影院暂无影厅</td>
          </tr>
          <tr v-for="h in rows" :key="h.id" class="hover:bg-slate-50/60">
            <td class="px-4 py-3 text-slate-500">{{ h.hallNo }}</td>
            <td class="px-4 py-3 font-medium text-slate-900">{{ h.name }}</td>
            <td class="px-4 py-3 text-slate-500">{{ HALL_TYPE[h.hallType] ?? '-' }}</td>
            <td class="px-4 py-3 text-slate-500">{{ h.rowCount }} 行 × {{ h.colCount }} 列</td>
            <td class="px-4 py-3 text-slate-500">{{ h.seatCount }}</td>
            <td class="px-4 py-3">
              <span
                class="rounded-full px-2 py-0.5 text-xs"
                :class="h.status === 1 ? 'bg-emerald-50 text-emerald-600' : 'bg-slate-100 text-slate-500'"
              >
                {{ h.status === 1 ? '启用中' : '已停用' }}
              </span>
            </td>
            <td class="px-4 py-3 text-right">
              <button class="text-xs text-brand-600 hover:underline" @click="openEdit(h)">编辑</button>
              <button
                class="ml-3 text-xs hover:underline"
                :class="h.status === 1 ? 'text-amber-600' : 'text-emerald-600'"
                @click="toggleStatus(h)"
              >
                {{ h.status === 1 ? '停用' : '启用' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <n-modal
      v-model:show="showModal"
      preset="card"
      class="max-w-[520px]"
      :title="editingId ? '编辑影厅' : '新增影厅'"
    >
      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <label class="text-sm sm:col-span-2 space-y-1">
          <span class="text-slate-500">影厅名称 *</span>
          <n-input v-model:value="form.name" class="mt-1" placeholder="如 1 号 IMAX 厅" />
        </label>
        <label class="text-sm sm:col-span-2 space-y-1">
          <span class="text-slate-500">影厅类型</span>
          <n-select v-model:value="form.hallType" :options="typeOptions" class="mt-1" />
        </label>

        <template v-if="!editingId">
          <label class="text-sm space-y-1">
            <span class="text-slate-500">座位行数</span>
            <n-input-number v-model:value="form.rowCount" class="mt-1 w-full" :min="1" :max="99" />
          </label>
          <label class="text-sm space-y-1">
            <span class="text-slate-500">座位列数</span>
            <n-input-number v-model:value="form.colCount" class="mt-1 w-full" :min="1" :max="99" />
          </label>
          <label class="text-sm space-y-1">
            <span class="text-slate-500">情侣座行号</span>
            <n-input v-model:value="form.coupleRows" class="mt-1" placeholder="如 9，留空表示无" />
          </label>
          <label class="text-sm space-y-1">
            <span class="text-slate-500">无障碍座行号</span>
            <n-input v-model:value="form.accessibleRows" class="mt-1" placeholder="如 1，留空表示无" />
          </label>
          <p class="text-xs text-slate-400 sm:col-span-2">
            座位在创建时一次性生成，之后不再调整，避免已售座位错位。
          </p>
        </template>
        <p v-else class="text-xs text-slate-400 sm:col-span-2">
          座位布局（{{ form.rowCount }} 行 × {{ form.colCount }} 列）已生成，不可修改。
        </p>
      </div>

      <template #footer>
        <div class="flex justify-end gap-2">
          <n-button @click="showModal = false">取消</n-button>
          <n-button type="primary" :loading="saving" @click="save">保存</n-button>
        </div>
      </template>
    </n-modal>
  </div>
</template>
