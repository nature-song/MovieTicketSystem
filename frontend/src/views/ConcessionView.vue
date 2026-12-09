<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useMessage } from 'naive-ui'

import { listPublicCinemas, type PublicCinema } from '@/api/cinema'
import {
  cancelConcessionOrder,
  createConcessionOrder,
  listMyConcessionOrders,
  listProducts,
  payConcessionOrder,
  type ConcessionOrderVO,
  type ProductVO,
} from '@/api/concession'
import AppHeader from '@/components/AppHeader.vue'
import QrCode from '@/components/QrCode.vue'
import { useCityStore } from '@/stores/city'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const message = useMessage()
const cityStore = useCityStore()
const userStore = useUserStore()

const cinemas = ref<PublicCinema[]>([])
const cinemaId = ref<number | null>(null)
const products = ref<ProductVO[]>([])
const cart = ref<Record<number, number>>({})
const currentOrder = ref<ConcessionOrderVO | null>(null)
const myOrders = ref<ConcessionOrderVO[]>([])
const submitting = ref(false)
const paying = ref(false)

const STATUS_TEXT: Record<number, string> = { 0: '待支付', 1: '已支付', 2: '已取货', 3: '已取消' }

const cartCount = computed(() => Object.values(cart.value).reduce((a, b) => a + b, 0))
const cartTotal = computed(() =>
  Number(
    products.value
      .reduce((sum, p) => sum + (cart.value[p.id] || 0) * Number(p.price), 0)
      .toFixed(2),
  ),
)

const cartLines = computed(() =>
  products.value
    .filter((p) => (cart.value[p.id] || 0) > 0)
    .map((p) => ({ product: p, quantity: cart.value[p.id] })),
)

async function loadCinemas() {
  try {
    cinemas.value = await listPublicCinemas(cityStore.city || undefined)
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
    products.value = await listProducts(cinemaId.value)
    cart.value = {}
  } catch {
    products.value = []
  }
}

async function loadMyOrders() {
  if (!userStore.isLoggedIn) {
    myOrders.value = []
    return
  }
  try {
    myOrders.value = await listMyConcessionOrders()
  } catch {
    myOrders.value = []
  }
}

onMounted(async () => {
  await loadCinemas()
  await loadProducts()
  await loadMyOrders()
})

async function changeCinema(id: number) {
  cinemaId.value = id
  await loadProducts()
}

function addItem(p: ProductVO) {
  if ((cart.value[p.id] || 0) >= Math.min(99, p.stock)) {
    message.warning('库存不足')
    return
  }
  cart.value = { ...cart.value, [p.id]: (cart.value[p.id] || 0) + 1 }
}

function removeItem(p: ProductVO) {
  const next = (cart.value[p.id] || 0) - 1
  cart.value = { ...cart.value, [p.id]: Math.max(next, 0) }
}

async function submitOrder() {
  if (cinemaId.value === null || cartCount.value === 0) {
    return
  }
  if (!userStore.isLoggedIn) {
    await router.push({ name: 'login', query: { redirect: '/snacks' } })
    return
  }
  submitting.value = true
  try {
    const items = cartLines.value.map((l) => ({ productId: l.product.id, quantity: l.quantity }))
    currentOrder.value = await createConcessionOrder(cinemaId.value, items)
    cart.value = {}
    message.success('卖品订单已创建')
    await loadMyOrders()
  } catch {
    // 错误由请求层提示
  } finally {
    submitting.value = false
  }
}

async function pay() {
  if (!currentOrder.value) {
    return
  }
  paying.value = true
  try {
    currentOrder.value = await payConcessionOrder(currentOrder.value.id)
    message.success('支付成功，取货码已生成')
    await loadMyOrders()
    await loadProducts()
  } catch {
    // 错误由请求层提示
  } finally {
    paying.value = false
  }
}

async function cancelOrder(o: ConcessionOrderVO) {
  try {
    await cancelConcessionOrder(o.id)
    message.success('已取消，库存已返还')
    await loadMyOrders()
    await loadProducts()
    if (currentOrder.value?.id === o.id) {
      currentOrder.value = null
    }
  } catch {
    // 错误由请求层提示
  }
}

function dt(v: string) {
  return v.replace('T', ' ').slice(5, 16)
}
</script>

<template>
  <div class="min-h-screen bg-[#f5f6f8]">
    <AppHeader />

    <main class="mx-auto max-w-6xl px-6 py-8">
      <h1 class="text-lg font-semibold text-slate-900">卖品</h1>
      <p class="mt-1 text-xs text-slate-400">爆米花、饮品等可在下单后到店凭取货码领取</p>

      <!-- 影院选择 -->
      <div class="no-scrollbar mt-5 flex gap-2 overflow-x-auto pb-1">
        <button
          v-for="c in cinemas"
          :key="c.id"
          class="shrink-0 rounded-full px-4 py-2 text-sm transition"
          :class="
            cinemaId === c.id
              ? 'bg-ink-900 font-medium text-white'
              : 'bg-white text-slate-600 hover:bg-slate-100'
          "
          @click="changeCinema(c.id)"
        >
          {{ c.name }}
        </button>
        <p v-if="cinemas.length === 0" class="py-2 text-xs text-slate-400">
          {{ cityStore.city ? '该城市暂无可购买卖品的影院' : '暂无营业中的影院' }}
        </p>
      </div>

      <div class="mt-6 grid gap-6 lg:grid-cols-[1fr_340px]">
        <!-- 商品 -->
        <section>
          <h2 class="text-sm font-medium text-slate-500">选择商品</h2>
          <div v-if="products.length === 0" class="mt-4 rounded-xl bg-white px-6 py-10 text-center text-sm text-slate-400">
            该影院暂未上架卖品
          </div>
          <div v-else class="mt-3 grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
            <div
              v-for="p in products"
              :key="p.id"
              class="flex items-center justify-between rounded-xl border border-slate-200 bg-white px-4 py-3"
            >
              <div class="min-w-0">
                <p class="truncate text-sm font-medium text-slate-900">{{ p.name }}</p>
                <p class="mt-1 text-xs text-slate-400">
                  {{ p.category || '卖品' }} · 库存 {{ p.stock }}
                </p>
                <p class="mt-1.5 text-sm font-semibold text-accent-600">¥{{ p.price }}</p>
              </div>

              <div v-if="cart[p.id] > 0" class="flex items-center gap-2">
                <button
                  class="flex h-7 w-7 items-center justify-center rounded-full border border-slate-200 text-slate-500 hover:border-accent-300 hover:text-accent-600"
                  @click="removeItem(p)"
                >
                  −
                </button>
                <span class="w-5 text-center text-sm font-medium">{{ cart[p.id] }}</span>
                <button
                  class="flex h-7 w-7 items-center justify-center rounded-full bg-accent-500 text-white hover:bg-accent-600"
                  @click="addItem(p)"
                >
                  +
                </button>
              </div>
              <button
                v-else
                class="rounded-full bg-accent-500 px-4 py-1.5 text-xs font-medium text-white transition hover:bg-accent-600"
                @click="addItem(p)"
              >
                加购
              </button>
            </div>
          </div>
        </section>

        <!-- 结算与当前订单 -->
        <aside class="space-y-4">
          <div class="rounded-2xl bg-white p-5 shadow-sm ring-1 ring-black/5">
            <h3 class="text-sm font-semibold text-slate-900">已选商品</h3>

            <div v-if="cartLines.length === 0" class="mt-3 text-xs text-slate-400">
              还没有选择商品
            </div>
            <ul v-else class="mt-3 space-y-2">
              <li v-for="l in cartLines" :key="l.product.id" class="flex items-center justify-between text-sm">
                <span class="text-slate-600">{{ l.product.name }} × {{ l.quantity }}</span>
                <span class="text-slate-900">¥{{ (Number(l.product.price) * l.quantity).toFixed(2) }}</span>
              </li>
            </ul>

            <div class="mt-4 flex items-center justify-between border-t border-slate-100 pt-3">
              <span class="text-sm text-slate-500">合计</span>
              <span class="text-lg font-semibold text-slate-900">¥{{ cartTotal }}</span>
            </div>

            <button
              class="mt-4 w-full rounded-full bg-accent-500 py-2.5 text-sm font-semibold text-white transition hover:bg-accent-600 disabled:opacity-60"
              :disabled="cartCount === 0 || submitting"
              @click="submitOrder"
            >
              {{ submitting ? '提交中…' : userStore.isLoggedIn ? '提交订单' : '登录后下单' }}
            </button>
          </div>

          <!-- 当前订单 -->
          <div v-if="currentOrder" class="rounded-2xl bg-white p-5 shadow-sm ring-1 ring-black/5">
            <div class="flex items-center justify-between">
              <h3 class="text-sm font-semibold text-slate-900">订单 {{ currentOrder.orderNo.slice(-6) }}</h3>
              <span
                class="rounded-full px-2 py-0.5 text-xs"
                :class="currentOrder.status === 1 ? 'bg-emerald-50 text-emerald-600' : 'bg-amber-50 text-amber-600'"
              >
                {{ STATUS_TEXT[currentOrder.status] }}
              </span>
            </div>

            <ul class="mt-3 space-y-1.5 text-sm text-slate-600">
              <li v-for="it in currentOrder.items" :key="it.productId" class="flex justify-between">
                <span>{{ it.productName }} × {{ it.quantity }}</span>
                <span>¥{{ (Number(it.price) * it.quantity).toFixed(2) }}</span>
              </li>
            </ul>
            <p class="mt-3 text-right text-sm font-semibold text-slate-900">
              共 ¥{{ currentOrder.totalAmount }}
            </p>

            <template v-if="currentOrder.status === 0">
              <button
                class="mt-3 w-full rounded-full bg-accent-500 py-2.5 text-sm font-semibold text-white transition hover:bg-accent-600 disabled:opacity-60"
                :disabled="paying"
                @click="pay"
              >
                {{ paying ? '支付中…' : '立即支付' }}
              </button>
              <button
                class="mt-2 w-full rounded-full border border-slate-200 py-2 text-xs text-slate-500 transition hover:border-slate-300"
                @click="cancelOrder(currentOrder)"
              >
                取消订单
              </button>
            </template>

            <template v-else-if="currentOrder.status === 1">
              <div class="mt-4 flex flex-col items-center gap-2 rounded-xl bg-slate-50 px-4 py-4">
                <QrCode :value="currentOrder.pickupCode ?? ''" :size="140" />
                <p class="text-xs text-slate-400">取货码</p>
                <p class="font-mono text-xl font-bold tracking-[0.3em] text-slate-900">
                  {{ currentOrder.pickupCode }}
                </p>
              </div>
              <p class="mt-2 text-center text-[11px] text-slate-400">
                到 {{ currentOrder.cinemaName }} 柜台出示取货码领取
              </p>
            </template>
          </div>
        </aside>
      </div>

      <!-- 历史订单 -->
      <section v-if="userStore.isLoggedIn && myOrders.length > 0" class="mt-10">
        <h2 class="text-sm font-medium text-slate-500">我的卖品订单</h2>
        <div class="mt-3 overflow-hidden rounded-xl border border-slate-200 bg-white">
          <table class="w-full text-sm">
            <thead class="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
              <tr>
                <th class="px-3 py-2 font-medium">单号</th>
                <th class="px-3 py-2 font-medium">影院</th>
                <th class="px-3 py-2 font-medium">金额</th>
                <th class="px-3 py-2 font-medium">状态</th>
                <th class="px-3 py-2 font-medium">取货码</th>
                <th class="px-3 py-2 font-medium">时间</th>
                <th class="px-3 py-2 text-right font-medium">操作</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-100">
              <tr v-for="o in myOrders" :key="o.id">
                <td class="px-3 py-2 text-slate-500">{{ o.orderNo }}</td>
                <td class="px-3 py-2 text-slate-600">{{ o.cinemaName }}</td>
                <td class="px-3 py-2 text-slate-900">¥{{ o.totalAmount }}</td>
                <td class="px-3 py-2">
                  <span
                    class="rounded-full px-2 py-0.5 text-xs"
                    :class="o.status === 1 ? 'bg-emerald-50 text-emerald-600' : 'bg-slate-100 text-slate-500'"
                  >
                    {{ STATUS_TEXT[o.status] }}
                  </span>
                </td>
                <td class="px-3 py-2 font-mono tracking-widest text-slate-700">
                  {{ o.pickupCode || '-' }}
                </td>
                <td class="px-3 py-2 text-slate-400">{{ dt(o.createdAt) }}</td>
                <td class="px-3 py-2 text-right">
                  <button
                    v-if="o.status === 0"
                    class="text-xs text-amber-600 hover:underline"
                    @click="currentOrder = o"
                  >
                    去支付
                  </button>
                  <button
                    v-else-if="o.status === 1"
                    class="text-xs text-brand-600 hover:underline"
                    @click="currentOrder = o"
                  >
                    看取货码
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </main>
  </div>
</template>
