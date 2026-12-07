<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { NButton, NInput, NInputNumber, NModal, NSelect, useMessage } from 'naive-ui'

import {
  createMovie,
  listAdminMovies,
  releaseMovie,
  updateMovie,
  updateMovieStatus,
  uploadMoviePoster,
  type MovieSavePayload,
} from '@/api/admin/movie'
import { useAdminStore } from '@/stores/admin'
import type { MovieVO } from '@/types/api'

const message = useMessage()
const store = useAdminStore()
const isSuper = computed(() => store.admin?.role === 2)

const keyword = ref('')
const statusFilter = ref(-1)
const rows = ref<MovieVO[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const loading = ref(false)

const statusOptions = [
  { label: '全部状态', value: -1 },
  { label: '已上架', value: 1 },
  { label: '已下架', value: 0 },
]

/** 档期筛选：决定影片能不能排片 */
const periodFilter = ref('')
const periodOptions = [
  { label: '全部档期', value: '' },
  { label: '未上映', value: 'upcoming' },
  { label: '上映中', value: 'showing' },
  { label: '已下映', value: 'offline' },
]

function periodState(m: MovieVO): { text: string; cls: string } {
  const today = new Date().toISOString().slice(0, 10)
  if (m.releaseDate > today) {
    return { text: '未上映', cls: 'bg-slate-100 text-slate-500' }
  }
  if (m.offlineDate && m.offlineDate < today) {
    return { text: '已下映', cls: 'bg-slate-100 text-slate-400' }
  }
  return { text: '上映中', cls: 'bg-sky-50 text-sky-600' }
}

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))

async function load() {
  loading.value = true
  try {
    const data = await listAdminMovies({
      keyword: keyword.value.trim() || undefined,
      status: statusFilter.value < 0 ? undefined : statusFilter.value,
      period: periodFilter.value || undefined,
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

function changePage(delta: number) {
  const next = page.value + delta
  if (next < 1 || next > totalPages.value) {
    return
  }
  page.value = next
  load()
}

/* ---------------- 编辑弹窗 ---------------- */
const showModal = ref(false)
const editingId = ref<number | null>(null)
const saving = ref(false)

const emptyForm = (): MovieSavePayload => ({
  title: '',
  genre: '',
  director: '',
  actors: '',
  country: '',
  language: '',
  duration: 120,
  releaseDate: '',
  offlineDate: null,
  intro: '',
})

const form = reactive<MovieSavePayload>(emptyForm())

function openCreate() {
  editingId.value = null
  Object.assign(form, emptyForm())
  showModal.value = true
}

function openEdit(m: MovieVO) {
  editingId.value = m.id
  Object.assign(form, {
    title: m.title,
    genre: m.genre ?? '',
    director: m.director ?? '',
    actors: m.actors ?? '',
    country: m.country ?? '',
    language: m.language ?? '',
    duration: m.duration,
    releaseDate: m.releaseDate,
    offlineDate: m.offlineDate,
    intro: m.intro ?? '',
  })
  showModal.value = true
}

async function save() {
  if (!form.title.trim()) {
    message.warning('请输入片名')
    return
  }
  if (!form.releaseDate) {
    message.warning('请选择上映日期')
    return
  }
  saving.value = true
  try {
    const payload: MovieSavePayload = {
      ...form,
      offlineDate: form.offlineDate || null,
    }
    if (editingId.value) {
      await updateMovie(editingId.value, payload)
      message.success('影片已更新')
    } else {
      await createMovie(payload)
      message.success('影片已创建')
    }
    showModal.value = false
    await load()
  } catch {
    // 错误由请求层提示
  } finally {
    saving.value = false
  }
}

async function handleRelease(m: MovieVO) {
  try {
    await releaseMovie(m.id)
    message.success(`《${m.title}》已上映，可开始排片`)
    await load()
  } catch {
    // 错误由请求层提示
  }
}

async function toggleStatus(m: MovieVO) {
  try {
    await updateMovieStatus(m.id, m.status === 1 ? 0 : 1)
    message.success(m.status === 1 ? '已下架' : '已上架')
    await load()
  } catch {
    // 错误由请求层提示
  }
}

/* ---------------- 海报上传 ---------------- */
const fileInput = ref<HTMLInputElement | null>(null)
const posterTarget = ref<number | null>(null)

function choosePoster(m: MovieVO) {
  posterTarget.value = m.id
  fileInput.value?.click()
}

async function onFileChange(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file || !posterTarget.value) {
    return
  }
  try {
    await uploadMoviePoster(posterTarget.value, file)
    message.success('海报已更新')
    await load()
  } catch {
    // 错误由请求层提示
  } finally {
    input.value = ''
    posterTarget.value = null
  }
}
</script>

<template>
  <div>
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div class="flex flex-wrap items-center gap-2">
        <div class="w-56">
          <n-input
            v-model:value="keyword"
            placeholder="搜索片名或编号"
            clearable
            @keyup.enter="search"
          />
        </div>
        <div class="w-36">
          <n-select
            v-model:value="statusFilter"
            :options="statusOptions"
            @update:value="search"
          />
        </div>
        <div class="w-32">
          <n-select v-model:value="periodFilter" :options="periodOptions" @update:value="search" />
        </div>
        <n-button @click="search">查询</n-button>
      </div>

      <n-button v-if="isSuper" type="primary" @click="openCreate">新增影片</n-button>
    </div>

    <div class="mt-4 overflow-hidden rounded-xl border border-slate-200 bg-white">
      <table class="w-full text-sm">
        <thead class="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
          <tr>
            <th class="px-4 py-3 font-medium">海报</th>
            <th class="px-4 py-3 font-medium">编号</th>
            <th class="px-4 py-3 font-medium">片名</th>
            <th class="px-4 py-3 font-medium">类型</th>
            <th class="px-4 py-3 font-medium">时长</th>
            <th class="px-4 py-3 font-medium">上映日期</th>
            <th class="px-4 py-3 font-medium">档期</th>
            <th class="px-4 py-3 font-medium">上架状态</th>
            <th class="px-4 py-3 text-right font-medium">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-if="loading">
            <td colspan="9" class="px-4 py-10 text-center text-slate-400">加载中…</td>
          </tr>
          <tr v-else-if="rows.length === 0">
            <td colspan="9" class="px-4 py-10 text-center text-slate-400">暂无影片</td>
          </tr>
          <tr v-for="m in rows" :key="m.id" class="hover:bg-slate-50/60">
            <td class="px-4 py-2">
              <div class="h-14 w-10 overflow-hidden rounded bg-slate-100">
                <img v-if="m.poster" :src="m.poster" :alt="m.title" class="h-full w-full object-cover" />
                <div v-else class="flex h-full items-center justify-center text-slate-300">
                  {{ m.title.slice(0, 1) }}
                </div>
              </div>
            </td>
            <td class="px-4 py-2 text-slate-500">{{ m.movieNo }}</td>
            <td class="px-4 py-2 font-medium text-slate-900">{{ m.title }}</td>
            <td class="px-4 py-2 text-slate-500">{{ m.genre || '-' }}</td>
            <td class="px-4 py-2 text-slate-500">{{ m.duration }} 分钟</td>
            <td class="px-4 py-2 text-slate-500">{{ m.releaseDate }}</td>
            <td class="px-4 py-2">
              <span
                class="rounded-full px-2 py-0.5 text-xs"
                :class="periodState(m).cls"
              >
                {{ periodState(m).text }}
              </span>
            </td>
            <td class="px-4 py-2">
              <span
                class="rounded-full px-2 py-0.5 text-xs"
                :class="m.status === 1 ? 'bg-emerald-50 text-emerald-600' : 'bg-slate-100 text-slate-500'"
              >
                {{ m.status === 1 ? '已上架' : '已下架' }}
              </span>
            </td>
            <td class="px-4 py-2 text-right">
              <template v-if="isSuper">
                <button class="text-xs text-brand-600 hover:underline" @click="openEdit(m)">
                  编辑
                </button>
                <button class="ml-3 text-xs text-brand-600 hover:underline" @click="choosePoster(m)">
                  海报
                </button>
                <button
                  v-if="periodState(m).text === '未上映'"
                  class="ml-3 text-xs text-sky-600 hover:underline"
                  @click="handleRelease(m)"
                >
                  立即上映
                </button>
                <button
                  class="ml-3 text-xs hover:underline"
                  :class="m.status === 1 ? 'text-amber-600' : 'text-emerald-600'"
                  @click="toggleStatus(m)"
                >
                  {{ m.status === 1 ? '下架' : '上架' }}
                </button>
              </template>
              <span v-else class="text-xs text-slate-300">只读</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="mt-3 flex items-center justify-between text-xs text-slate-500">
      <span>共 {{ total }} 部</span>
      <div class="flex items-center gap-2">
        <button class="rounded border border-slate-200 px-2 py-1 disabled:opacity-40" :disabled="page <= 1" @click="changePage(-1)">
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

    <input ref="fileInput" type="file" accept="image/*" class="hidden" @change="onFileChange" />

    <n-modal v-model:show="showModal" preset="card" class="max-w-[640px]" :title="editingId ? '编辑影片' : '新增影片'">
      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <label class="text-sm space-y-1">
          <span class="text-slate-500">片名 *</span>
          <n-input v-model:value="form.title" class="mt-1" placeholder="请输入片名" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">类型</span>
          <n-input v-model:value="form.genre" class="mt-1" placeholder="如 科幻,冒险" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">导演</span>
          <n-input v-model:value="form.director" class="mt-1" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">主演</span>
          <n-input v-model:value="form.actors" class="mt-1" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">制片国家</span>
          <n-input v-model:value="form.country" class="mt-1" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">语言</span>
          <n-input v-model:value="form.language" class="mt-1" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">片长（分钟）</span>
          <n-input-number v-model:value="form.duration" class="mt-1 w-full" :min="1" :max="600" />
        </label>
        <label class="text-sm space-y-1">
          <span class="text-slate-500">上映日期 *</span>
          <input
            v-model="form.releaseDate"
            type="date"
            class="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>
        <label class="text-sm sm:col-span-2 space-y-1">
          <span class="text-slate-500">下映日期</span>
          <input
            v-model="form.offlineDate as string"
            type="date"
            class="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>
        <label class="text-sm sm:col-span-2 space-y-1">
          <span class="text-slate-500">简介</span>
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
