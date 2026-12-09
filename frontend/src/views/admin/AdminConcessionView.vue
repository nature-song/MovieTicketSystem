<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { NButton, NInputNumber, NModal, NSelect, useMessage } from 'naive-ui'

import { listCinemas } from '@/api/admin/cinema'
import {
  listAdminConcessionOrders,
  listAdminProducts,
  updateAdminProduct,
  verifyConcessionOrder,
  type ConcessionOrderVO,
  type ProductVO,
} from '@/api/concession'
import { useAdminStore } from '@/stores/admin'
import type { CinemaVO } from '@/types/admin'

const message = useMessage()
const store = useAdminStore()
const isSuper = computed(() => store.admin?.role === 2)

const cinemas = ref<CinemaVO[]>([])
const cinemaId = ref<number | null>(null)
const products = ref<ProductVO[]>([])
const orders = ref<ConcessionOrderVO[]>([])
const statusFilter = ref(-1)
const loading = ref(false)

const STATUS_TEXT: Record<number, string> = { 0: '待支付', 1: '已支付', 2: '已取货', 3: '已取消' }
const statusOptions = [
  { label: '全部状态', value: -1 },
  { label: '待支付', value: 0 },
  { label: '已支付', value: 1 },
  { label: '已取货', value: 2 },
  { label: '已取消', value: 3 },
]

const cinemaOptions = computed(() => cinemas.value.map((c) => ({ label: c.name, value: c.id })))

async function loadBase() {
  try {
    cinemas.value = await listCinemas()
    if (cinemas.value.length > 0 && cinemaId.value === null) {
      cinemaId.value = cinemas.value[0].id
    }
  } catch {
    cinemas.value = []
  }
}

async function loadProducts() {
  if (cinemaId.value === null) {
    products.value = []
    return
  }
  try {
    products.value = await listAdminProducts(cinemaId.value)
  } catch {
    products.value = []
  }
}

async function loadOrders() {
  loading.value = true
  try {
    orders.value = await listAdminConcessionOrders(statusFilter.value < 0 ? undefined : statusFilter.value)
  } catch {
    orders.value = []
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await loadBase()
  await Promise.all([loadProducts(), loadOrders()])
})

async function changeCinema(id: number) {
  cinemaId.value = id
  await loadProducts()
}

/* ---------------- 商品编辑 ---------------- */
const editShow = ref(false)
const editing = ref<ProductVO | null>(null)
const editSaving = ref(false)
const editForm = reactive({ name: '', category: '', price: 0, stock: 0, status: 1 })

function openEdit(p: ProductVO) {
  editing.value = p
  Object.assign(editForm, {
    name: p.name,
    category: p.category || '',
    price: Number(p.price),
    stock: p.stock,
    status: p.status,
  })
  editShow.value = true
}

async function saveEdit() {
  if (!editing.value || !editForm.name.trim()) {
    message.warning('请填写商品名称')
    return
  }
  editSaving.value = true
  try {
    await updateAdminProduct(editing.value.id, {
      name: editForm.name.trim(),
      category: editForm.category.trim(),
      price: editForm.price,
      stock: editForm.stock,
      status: editForm.status,
    })
    message.success('商品已更新')
    editShow.value = false
    await loadProducts()
  } catch {
    // 错误由请求层提示
  } finally {
    editSaving.value = false
  }
}

/* ---------------- 核销 ---------------- */
const verifyingId = ref<number | null>(null)

async function handleVerify(o: ConcessionOrderVO) {
  verifyingId.value = o.id
  try {
    await verifyConcessionOrder(o.id)
    message.success('已核销，顾客可取货')
    await loadOrders()
  } catch {
    // 错误由请求层提示
  } finally {
    verifyingId.value = null
  }
}

function dt(v: string) {
  return v.replace('T', ' ').slice(5, 16)
}
</script>

<template>
  <div>
    <!-- 商品管理 -->
    <section>
      <div class="flex items-center justify-between">
        <h2 class="text-sm font-medium text-slate-500">卖品管理（{{ cinemaOptions.find((c) => c.value === cinemaId)?.label || '' }}）</h2>
        <div class="w-56">
          <n-select :value="cinemaId" :options="cinemaOptions" :disabled="!isSuper" @update:value="changeCinema" />
        </div>
      </div>

      <div class="mt-3 overflow-hidden rounded-xl border border-slate-200 bg-white">
        <table class="w-full text-sm">
          <thead class="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
            <tr>
              <th class="px-3 py-2 font-medium">名称</th>
              <th class="px-3 py-2 font-medium">分类</th>
              <th class="px-3 py-2 font-medium">价格</th>
              <th class="px-3 py-2 font-medium">库存</th>
              <th class="px-3 py-2 font-medium">状态</th>
              <th class="px-3 py-2 text-right font-medium">操作</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100">
            <tr v-if="products.length === 0">
              <td colspan="6" class="px-3 py-8 text-center text-xs text-slate-400">暂无商品</td>
            </tr>
            <tr v-for="p in products" :key="p.id" class="hover:bg-slate-50/60">
              <td class="px-3 py-2 font-medium text-slate-900">{{ p.name }}</td>
              <td class="px-3 py-2 text-slate-500">{{ p.category || '-' }}</td>
              <td class="px-3 py-2 text-slate-700">¥{{ p.price }}</td>
              <td class="px-3 py-2 text-slate-500">{{ p.stock }}</td>
              <td class="px-3 py-2">
                <span
                  class="rounded-full px-2 py-0.5 text-xs"
                  :class="p.status === 1 ? 'bg-emerald-50 text-emerald-600' : 'bg-slate-100 text-slate-500'"
                >
                  {{ p.status === 1 ? '在售' : '已停售' }}
                </span>
              </td>
              <td class="px-3 py-2 text-right">
                <button class="text-xs text-brand-600 hover:underline" @click="openEdit(p)">编辑</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <!-- 订单与核销 -->
    <section class="mt-8">
      <div class="flex items-center justify-between">
        <h2 class="text-sm font-medium text-slate-500">卖品订单</h2>
        <div class="flex items-center gap-2">
          <div class="w-32">
            <n-select v-model:value="statusFilter" :options="statusOptions" @update:value="loadOrders" />
          </div>
          <n-button size="small" @click="loadOrders">刷新</n-button>
        </div>
      </div>

      <div class="mt-3 overflow-hidden rounded-xl border border-slate-200 bg-white">
        <table class="w-full text-sm">
          <thead class="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
            <tr>
              <th class="px-3 py-2 font-medium">单号</th>
              <th class="px-3 py-2 font-medium">用户</th>
              <th class="px-3 py-2 font-medium">影院</th>
              <th class="px-3 py-2 font-medium">金额</th>
              <th class="px-3 py-2 font-medium">状态</th>
              <th class="px-3 py-2 font-medium">取货码</th>
              <th class="px-3 py-2 font-medium">时间</th>
              <th class="px-3 py-2 text-right font-medium">操作</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100">
            <tr v-if="loading">
              <td colspan="8" class="px-3 py-8 text-center text-xs text-slate-400">加载中…</td>
            </tr>
            <tr v-else-if="orders.length === 0">
              <td colspan="8" class="px-3 py-8 text-center text-xs text-slate-400">暂无卖品订单</td>
            </tr>
            <tr v-for="o in orders" :key="o.id" class="hover:bg-slate-50/60">
              <td class="px-3 py-2 text-slate-500">{{ o.orderNo }}</td>
              <td class="px-3 py-2 text-slate-600">{{ o.userPhone }}</td>
              <td class="px-3 py-2 text-slate-500">{{ o.cinemaName }}</td>
              <td class="px-3 py-2 text-slate-700">¥{{ o.totalAmount }}</td>
              <td class="px-3 py-2">
                <span
                  class="rounded-full px-2 py-0.5 text-xs"
                  :class="o.status === 1 ? 'bg-emerald-50 text-emerald-600' : 'bg-slate-100 text-slate-500'"
                >
                  {{ STATUS_TEXT[o.status] }}
                </span>
              </td>
              <td class="px-3 py-2 font-mono tracking-widest text-slate-700">{{ o.pickupCode || '-' }}</td>
              <td class="px-3 py-2 text-slate-400">{{ dt(o.createdAt) }}</td>
              <td class="px-3 py-2 text-right">
                <button
                  v-if="o.status === 1"
                  class="text-xs text-emerald-600 hover:underline"
                  :disabled="verifyingId === o.id"
                  @click="handleVerify(o)"
                >
                  {{ verifyingId === o.id ? '核销中' : '核销取货' }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <!-- 商品编辑弹窗 -->
    <n-modal v-model:show="editShow" preset="card" class="max-w-[420px]" title="编辑卖品">
      <div class="space-y-4">
        <label class="block space-y-1 text-sm">
          <span class="text-slate-500">名称</span>
          <n-input-number
            v-model:value="editForm.price"
            :min="0.01"
            :step="1"
            class="hidden"
          />
        </label>
        <label class="block space-y-1 text-sm">
          <span class="text-slate-500">名称</span>
          <input
            v-model="editForm.name"
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>
        <label class="block space-y-1 text-sm">
          <span class="text-slate-500">分类</span>
          <input
            v-model="editForm.category"
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand-500"
          />
        </label>
        <label class="block space-y-1 text-sm">
          <span class="text-slate-500">价格（元）</span>
          <n-input-number v-model:value="editForm.price" :min="0.01" class="w-full" />
        </label>
        <label class="block space-y-1 text-sm">
          <span class="text-slate-500">库存</span>
          <n-input-number v-model:value="editForm.stock" :min="0" class="w-full" />
        </label>
        <label class="block space-y-1 text-sm">
          <span class="text-slate-500">状态</span>
          <n-select
            v-model:value="editForm.status"
            :options="[
              { label: '在售', value: 1 },
              { label: '停售', value: 0 },
            ]"
          />
        </label>
      </div>
      <template #footer>
        <div class="flex justify-end gap-2">
          <n-button @click="editShow = false">取消</n-button>
          <n-button type="primary" :loading="editSaving" @click="saveEdit">保存</n-button>
        </div>
      </template>
    </n-modal>
  </div>
</template>
