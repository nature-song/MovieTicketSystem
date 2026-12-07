<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { NButton, NInput, NModal, useMessage } from 'naive-ui'

import {
  createCinema,
  listCinemas,
  updateCinema,
  updateCinemaStatus,
  type CinemaSavePayload,
} from '@/api/admin/cinema'
import { useAdminStore } from '@/stores/admin'
import type { CinemaVO } from '@/types/admin'

const message = useMessage()
const store = useAdminStore()
const isSuper = computed(() => store.admin?.role === 2)

const rows = ref<CinemaVO[]>([])
const loading = ref(false)

async function load() {
  loading.value = true
  try {
    rows.value = await listCinemas()
  } catch {
    rows.value = []
  } finally {
    loading.value = false
  }
}

onMounted(load)

const showModal = ref(false)
const editingId = ref<number | null>(null)
const saving = ref(false)

const emptyForm = (): CinemaSavePayload => ({
  name: '',
  city: '',
  address: '',
  phone: '',
  openTime: '09:00',
  closeTime: '23:59',
  intro: '',
})

const form = reactive<CinemaSavePayload>(emptyForm())

function openCreate() {
  editingId.value = null
  Object.assign(form, emptyForm())
  showModal.value = true
}

function openEdit(c: CinemaVO) {
  editingId.value = c.id
  Object.assign(form, {
    name: c.name,
    city: c.city,
    address: c.address,
    phone: c.phone ?? '',
    openTime: (c.openTime ?? '09:00').slice(0, 5),
    closeTime: (c.closeTime ?? '23:59').slice(0, 5),
    intro: c.intro ?? '',
  })
  showModal.value = true
}

async function save() {
  if (!form.name.trim() || !form.city.trim() || !form.address.trim()) {
    message.warning('名称、城市、地址为必填项')
    return
  }
  saving.value = true
  try {
    const payload: CinemaSavePayload = {
      ...form,
      openTime: form.openTime.length === 5 ? `${form.openTime}:00` : form.openTime,
      closeTime: form.closeTime.length === 5 ? `${form.closeTime}:00` : form.closeTime,
    }
    if (editingId.value) {
      await updateCinema(editingId.value, payload)
      message.success('影院信息已更新')
    } else {
      await createCinema(payload)
      message.success('影院已创建')
    }
    showModal.value = false
    await load()
  } catch {
    // 错误由请求层提示
  } finally {
    saving.value = false
  }
}

async function toggleStatus(c: CinemaVO) {
  try {
    await updateCinemaStatus(c.id, c.status === 1 ? 0 : 1)
    message.success(c.status === 1 ? '已停业' : '已恢复营业')
    await load()
  } catch {
    // 错误由请求层提示
  }
}
</script>

<template>
  <div>
    <div class="flex items-center justify-between">
      <p class="text-sm text-slate-500">
        {{ isSuper ? '可管理全部影院' : '仅可维护本影院信息' }}
      </p>
      <n-button v-if="isSuper" type="primary" @click="openCreate">新增影院</n-button>
    </div>

    <div class="mt-4 overflow-hidden rounded-xl border border-slate-200 bg-white">
      <table class="w-full text-sm">
        <thead class="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
          <tr>
            <th class="px-4 py-3 font-medium">编号</th>
            <th class="px-4 py-3 font-medium">影院名称</th>
            <th class="px-4 py-3 font-medium">城市</th>
            <th class="px-4 py-3 font-medium">地址</th>
            <th class="px-4 py-3 font-medium">营业时间</th>
            <th class="px-4 py-3 font-medium">影厅</th>
            <th class="px-4 py-3 font-medium">状态</th>
            <th class="px-4 py-3 text-right font-medium">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-if="loading">
            <td colspan="8" class="px-4 py-10 text-center text-slate-400">加载中…</td>
          </tr>
          <tr v-else-if="rows.length === 0">
            <td colspan="8" class="px-4 py-10 text-center text-slate-400">暂无影院</td>
          </tr>
          <tr v-for="c in rows" :key="c.id" class="hover:bg-slate-50/60">
            <td class="px-4 py-3 text-slate-500">{{ c.cinemaNo }}</td>
            <td class="px-4 py-3 font-medium text-slate-900">{{ c.name }}</td>
            <td class="px-4 py-3 text-slate-500">{{ c.city }}</td>
            <td class="px-4 py-3 text-slate-500">{{ c.address }}</td>
            <td class="px-4 py-3 text-slate-500">
              {{ (c.openTime ?? '').slice(0, 5) }} - {{ (c.closeTime ?? '').slice(0, 5) }}
            </td>
            <td class="px-4 py-3 text-slate-500">{{ c.hallCount }}</td>
            <td class="px-4 py-3">
              <span
                class="rounded-full px-2 py-0.5 text-xs"
                :class="c.status === 1 ? 'bg-emerald-50 text-emerald-600' : 'bg-slate-100 text-slate-500'"
              >
                {{ c.status === 1 ? '营业中' : '已停业' }}
              </span>
            </td>
            <td class="px-4 py-3 text-right">
              <button class="text-xs text-brand-600 hover:underline" @click="openEdit(c)">编辑</button>
              <button
                v-if="isSuper"
                class="ml-3 text-xs hover:underline"
                :class="c.status === 1 ? 'text-amber-600' : 'text-emerald-600'"
                @click="toggleStatus(c)"
              >
                {{ c.status === 1 ? '停业' : '恢复' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <n-modal v-model:show="showModal" preset="card" class="max-w-[560px]" :title="editingId ? '编辑影院' : '新增影院'">
      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <label class="text-sm sm:col-span-2 space-y-1">
          <span class="text-slate-500">影院名称 *</span>
          <n-input v-model:value="form.name" class="mt-1" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">城市 *</span>
          <n-input v-model:value="form.city" class="mt-1" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">联系电话</span>
          <n-input v-model:value="form.phone" class="mt-1" />
        </label>
        <label class="text-sm sm:col-span-2 space-y-1">
          <span class="text-slate-500">详细地址 *</span>
          <n-input v-model:value="form.address" class="mt-1" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">开始营业</span>
          <input
            v-model="form.openTime"
            type="time"
            class="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">结束营业</span>
          <input
            v-model="form.closeTime"
            type="time"
            class="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>
        <label class="text-sm sm:col-span-2 space-y-1">
          <span class="text-slate-500">影院简介</span>
          <n-input v-model:value="form.intro" type="textarea" :rows="3" class="mt-1" />
        </label>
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
