<script setup lang="ts">
import { computed, nextTick, onMounted, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink } from 'vue-router'
import { NInput, NModal, NSelect, NSkeleton, useMessage } from 'naive-ui'

import { getMemberLevels, getMemberProgress } from '@/api/member'
import { getOrderCounts } from '@/api/order'
import { changePassword, getProfile, updateProfile, uploadAvatar } from '@/api/user'
import AppHeader from '@/components/AppHeader.vue'
import { useUserStore } from '@/stores/user'
import type {
  MemberLevelVO,
  MemberProgressVO,
  OrderStatusCountVO,
  UserProfileVO,
} from '@/types/api'

const store = useUserStore()
const message = useMessage()
const { t } = useI18n()

const loading = ref(true)
const progress = ref<MemberProgressVO | null>(null)
const counts = ref<OrderStatusCountVO[]>([])
const profile = ref<UserProfileVO | null>(null)
const levels = ref<MemberLevelVO[]>([])
const levelIndex = ref(0)

/** 各等级卡面配色，等级越高越厚重 */
const LEVEL_SKIN: Record<number, string> = {
  1: 'from-slate-500 to-slate-700 ring-white/10',
  2: 'from-slate-300 to-slate-500 ring-white/30',
  3: 'from-amber-400 to-orange-600 ring-amber-200/40',
  4: 'from-[#2b3242] via-[#3d4661] to-[#14161a] ring-indigo-300/30',
  5: 'from-[#1b1f3a] via-[#4c2a86] to-[#0d1020] ring-amber-300/40',
}

/** 等级权益（演示口径，部分为规划中的权益） */
const LEVEL_PERKS: Record<number, string[]> = {
  1: ['在线选座购票', '积分正常累积', '订单随时查询'],
  2: ['购票折扣', '积分加速累积', '生日当月赠券', '专属客服入口'],
  3: ['购票折扣', '积分加速累积', '生日双倍积分', '优先参与观影活动'],
  4: ['更高购票折扣', '积分加速累积', '专属取票通道', '指定场次免费升舱'],
  5: ['最高购票折扣', '积分双倍累积', '专属观影顾问', '年度观影报告', '线下首映优先邀请'],
}

const currentLevelNo = computed(() => progress.value?.currentLevel.levelNo ?? 1)

const activeLevel = computed<MemberLevelVO | null>(() => levels.value[levelIndex.value] ?? null)

function levelSkin(levelNo: number) {
  return LEVEL_SKIN[levelNo] ?? LEVEL_SKIN[1]
}

function levelPerks(levelNo: number) {
  return LEVEL_PERKS[levelNo] ?? LEVEL_PERKS[1]
}

function scrollToLevel(i: number) {
  levelIndex.value = i
  window.setTimeout(() => {
    document.getElementById(`level-card-${i}`)?.scrollIntoView({
      behavior: 'smooth',
      block: 'nearest',
      inline: 'center',
    })
  }, 0)
}

function shiftLevel(delta: number) {
  const len = levels.value.length
  if (len === 0) return
  scrollToLevel((levelIndex.value + delta + len) % len)
}

/** 进度条宽度，挂载后再赋值以触发过渡动画 */
const barWidth = ref(0)

const ORDER_ENTRIES = computed(() => [
  { label: t('status.0'), status: 0 },
  { label: t('status.1'), status: 1 },
  { label: t('status.2'), status: 2 },
  { label: t('status.4'), status: 4 },
])

const genderOptions = computed(() => [
  { label: t('profile.genderUnknown'), value: 0 },
  { label: t('profile.genderMale'), value: 1 },
  { label: t('profile.genderFemale'), value: 2 },
])

function genderText(v: number | undefined) {
  if (v === 1) return t('profile.genderMale')
  if (v === 2) return t('profile.genderFemale')
  return t('profile.genderUnknown')
}

function countOf(status: number) {
  return counts.value.find((c) => c.status === status)?.total ?? 0
}

async function loadProfile() {
  profile.value = await getProfile()
}

onMounted(async () => {
  try {
    const [, p, c] = await Promise.all([
      store.fetchMe(),
      getMemberProgress(),
      getOrderCounts(),
    ])
    progress.value = p
    counts.value = c
    try {
      levels.value = await getMemberLevels()
      const idx = levels.value.findIndex((l) => l.levelNo === p.currentLevel.levelNo)
      levelIndex.value = idx >= 0 ? idx : 0
    } catch {
      levels.value = []
    }
    await loadProfile()
    await nextTick()
    window.setTimeout(() => {
      barWidth.value = Math.round((p.progress ?? 0) * 1000) / 10
    }, 120)
  } catch {
    // 错误由请求层提示
  } finally {
    loading.value = false
  }
})

const basic = computed(() => [
  { label: t('settings.nickname'), value: profile.value?.nickname ?? '-' },
  { label: t('profile.gender'), value: genderText(profile.value?.gender) },
  { label: t('profile.birthday'), value: profile.value?.birthday ?? t('profile.notSet') },
  { label: t('profile.email'), value: profile.value?.email ?? t('profile.notSet') },
  { label: t('settings.phone'), value: profile.value?.phone ?? '-' },
  { label: t('settings.userNo'), value: profile.value?.userNo ?? '-' },
])

/* ---------------- 编辑资料 ---------------- */
const editShow = ref(false)
const saving = ref(false)
const form = reactive({ nickname: '', gender: 0, birthday: '', email: '' })

/* ---------------- 头像 ---------------- */
const avatarInput = ref<HTMLInputElement | null>(null)
const avatarUploading = ref(false)

function pickAvatar() {
  avatarInput.value?.click()
}

async function onAvatarChange(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) {
    return
  }
  if (!file.type.startsWith('image/')) {
    message.warning('请选择图片文件')
    return
  }
  if (file.size > 2 * 1024 * 1024) {
    message.warning('头像不能超过 2MB')
    return
  }
  avatarUploading.value = true
  try {
    profile.value = await uploadAvatar(file)
    await store.fetchMe()
    message.success('头像已更新')
  } catch {
    // 错误由请求层提示
  } finally {
    avatarUploading.value = false
    input.value = ''
  }
}

function openEdit() {
  const p = profile.value
  Object.assign(form, {
    nickname: p?.nickname ?? '',
    gender: p?.gender ?? 0,
    birthday: p?.birthday ?? '',
    email: p?.email ?? '',
  })
  editShow.value = true
}

async function saveProfile() {
  if (!form.nickname.trim()) {
    message.warning(t('profile.fillRequired'))
    return
  }
  saving.value = true
  try {
    profile.value = await updateProfile({
      nickname: form.nickname.trim(),
      avatar: profile.value?.avatar ?? null,
      gender: form.gender,
      birthday: form.birthday || null,
      email: form.email.trim() || null,
    })
    await store.fetchMe()
    message.success(t('profile.saved'))
    editShow.value = false
  } catch {
    // 错误由请求层提示
  } finally {
    saving.value = false
  }
}

/* ---------------- 修改密码 ---------------- */
const pwdShow = ref(false)
const pwdSaving = ref(false)
const pwdForm = reactive({ oldPassword: '', newPassword: '', confirmPassword: '' })

function openPassword() {
  Object.assign(pwdForm, { oldPassword: '', newPassword: '', confirmPassword: '' })
  pwdShow.value = true
}

async function savePassword() {
  if (!pwdForm.oldPassword || !pwdForm.newPassword) {
    message.warning(t('profile.fillRequired'))
    return
  }
  if (pwdForm.newPassword.length < 6) {
    message.warning(t('profile.passwordShort'))
    return
  }
  if (pwdForm.newPassword !== pwdForm.confirmPassword) {
    message.warning(t('profile.passwordMismatch'))
    return
  }
  pwdSaving.value = true
  try {
    await changePassword({ oldPassword: pwdForm.oldPassword, newPassword: pwdForm.newPassword })
    message.success(t('profile.passwordChanged'))
    pwdShow.value = false
  } catch {
    // 错误由请求层提示
  } finally {
    pwdSaving.value = false
  }
}
</script>

<template>
  <div class="min-h-screen bg-[#f5f6f8]">
    <AppHeader />

    <main class="mx-auto max-w-3xl px-6 py-8">
      <h1 class="text-lg font-semibold text-slate-900">{{ t('settings.title') }}</h1>

      <div v-if="loading" class="mt-6 space-y-3">
        <n-skeleton height="150px" :sharp="false" />
        <n-skeleton height="100px" :sharp="false" />
      </div>

      <template v-else>
        <!-- 头像与账号 -->
        <section
          class="mt-6 flex items-center gap-4 rounded-2xl bg-white p-5 shadow-sm ring-1 ring-black/5"
        >
          <img
            v-if="profile?.avatar"
            :src="profile.avatar"
            alt="头像"
            class="h-16 w-16 rounded-full object-cover ring-2 ring-slate-100"
          />
          <div
            v-else
            class="flex h-16 w-16 items-center justify-center rounded-full bg-slate-100 text-xl font-medium text-slate-400"
          >
            {{ profile?.nickname?.slice(0, 1) || '用' }}
          </div>

          <div class="min-w-0 flex-1">
            <p class="truncate text-base font-semibold text-slate-900">
              {{ profile?.nickname || '-' }}
            </p>
            <p class="mt-0.5 text-xs text-slate-400">
              {{ profile?.userNo }} · {{ profile?.levelName || '普通会员' }} · 积分
              {{ profile?.points ?? 0 }}
            </p>
          </div>

          <button
            class="shrink-0 rounded-full border border-slate-200 px-4 py-1.5 text-xs text-slate-600 transition hover:border-accent-300 hover:text-accent-600 disabled:opacity-60"
            :disabled="avatarUploading"
            @click="pickAvatar"
          >
            {{ avatarUploading ? '上传中…' : '更换头像' }}
          </button>
          <input
            ref="avatarInput"
            type="file"
            accept="image/jpeg,image/png,image/webp"
            class="hidden"
            @change="onAvatarChange"
          />
        </section>

        <!-- 会员卡：按等级区分卡面，可左右切换预览 -->
        <section v-if="progress" class="mt-6">
          <div class="flex items-center justify-between">
            <h2 class="text-sm font-medium text-slate-500">会员卡</h2>
            <div v-if="levels.length > 1" class="flex items-center gap-2">
              <button
                class="flex h-7 w-7 items-center justify-center rounded-full border border-slate-200 bg-white text-slate-500 transition hover:border-accent-300 hover:text-accent-600"
                @click="shiftLevel(-1)"
              >
                ‹
              </button>
              <span class="text-xs text-slate-400">{{ levelIndex + 1 }} / {{ levels.length }}</span>
              <button
                class="flex h-7 w-7 items-center justify-center rounded-full border border-slate-200 bg-white text-slate-500 transition hover:border-accent-300 hover:text-accent-600"
                @click="shiftLevel(1)"
              >
                ›
              </button>
            </div>
          </div>

          <!-- 一次只展示一个等级，左右箭头切换 -->
          <div v-if="activeLevel" class="mt-3">
            <div
              class="rounded-2xl bg-gradient-to-br p-6 text-white shadow-lg ring-1 transition-all duration-300"
              :class="levelSkin(activeLevel.levelNo)"
            >
              <div class="flex items-start justify-between">
                <div>
                  <p class="text-[11px] tracking-widest text-white/60">XIYI CINEMA · 会员</p>
                  <p class="mt-1 text-3xl font-bold">{{ activeLevel.levelName }}</p>
                </div>
                <span
                  v-if="activeLevel.levelNo === currentLevelNo"
                  class="rounded-full bg-white/20 px-3 py-1 text-[11px] backdrop-blur"
                >
                  当前等级
                </span>
              </div>

              <div class="mt-6 flex items-end justify-between text-xs">
                <div>
                  <p class="text-white/60">购票折扣</p>
                  <p class="mt-1 text-2xl font-semibold">
                    {{ (Number(activeLevel.discountRate) * 10).toFixed(1) }} 折
                  </p>
                </div>
                <div class="text-right">
                  <p class="text-white/60">积分倍率</p>
                  <p class="mt-1 text-2xl font-semibold">{{ Number(activeLevel.pointRate) }}x</p>
                </div>
              </div>

              <div class="mt-6 border-t border-white/15 pt-4">
                <p class="text-[11px] text-white/50">
                  {{
                    Number(activeLevel.minConsume) > 0
                      ? `累计消费满 ¥${Number(activeLevel.minConsume).toFixed(0)} 可享`
                      : '注册即可享有'
                  }}
                </p>
                <ul class="mt-2 grid grid-cols-2 gap-x-4 gap-y-1.5 text-xs text-white/85">
                  <li
                    v-for="perk in levelPerks(activeLevel.levelNo)"
                    :key="perk"
                    class="flex items-start gap-1.5"
                  >
                    <span class="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-white/70"></span>
                    {{ perk }}
                  </li>
                </ul>
              </div>
            </div>

            <p class="mt-2 text-center text-[11px] text-slate-400">
              点击右上角箭头切换查看其他等级
            </p>
          </div>

          <div v-if="levels.length > 1" class="mt-1 flex justify-center gap-1.5">
            <button
              v-for="(lv, i) in levels"
              :key="lv.id"
              class="h-1.5 rounded-full transition-all"
              :class="i === levelIndex ? 'w-5 bg-accent-500' : 'w-1.5 bg-slate-300 hover:bg-slate-400'"
              :aria-label="lv.levelName"
              @click="scrollToLevel(i)"
            ></button>
          </div>
        </section>

        <!-- 升级进度 -->
        <section
          v-if="progress"
          class="mt-4 rounded-xl border border-slate-200 bg-white px-5 py-4"
        >
          <div class="flex items-baseline justify-between text-xs text-slate-500">
            <span>累计消费 ¥{{ progress.totalConsume }}</span>
            <span v-if="progress.nextLevel">
              距 {{ progress.nextLevel.levelName }} 还差 ¥{{ progress.remainingAmount }}
            </span>
            <span v-else>已达最高等级</span>
          </div>
          <div class="mt-2 h-2 overflow-hidden rounded-full bg-slate-100">
            <div
              class="h-full rounded-full bg-accent-500 transition-all duration-1000 ease-out"
              :style="{ width: barWidth + '%' }"
            ></div>
          </div>
          <div class="mt-1.5 flex justify-between text-[11px] text-slate-400">
            <span>¥{{ progress.currentThreshold }}</span>
            <span v-if="progress.nextThreshold !== null">¥{{ progress.nextThreshold }}</span>
          </div>
        </section>

        <!-- 我的订单快捷入口 -->
        <section class="mt-8">
          <div class="flex items-center justify-between">
            <h2 class="text-sm font-medium text-slate-500">{{ t('settings.myOrders') }}</h2>
            <RouterLink to="/orders" class="text-xs text-accent-600 hover:underline">
              {{ t('settings.viewAll') }}
            </RouterLink>
          </div>

          <div
            class="mt-3 grid grid-cols-4 gap-px overflow-hidden rounded-xl border border-slate-200 bg-slate-200"
          >
            <RouterLink
              v-for="e in ORDER_ENTRIES"
              :key="e.status"
              :to="`/orders?status=${e.status}`"
              class="bg-white px-3 py-4 text-center transition hover:bg-slate-50"
            >
              <p
                class="text-lg font-semibold"
                :class="countOf(e.status) > 0 ? 'text-slate-900' : 'text-slate-300'"
              >
                {{ countOf(e.status) }}
              </p>
              <p class="mt-0.5 text-xs text-slate-500">{{ e.label }}</p>
            </RouterLink>
          </div>
        </section>

        <!-- 基本资料 -->
        <section class="mt-8">
          <div class="flex items-center justify-between">
            <h2 class="text-sm font-medium text-slate-500">{{ t('settings.basicInfo') }}</h2>
            <button
              class="rounded-full border border-slate-200 bg-white px-4 py-1.5 text-xs text-slate-600 transition hover:border-accent-300 hover:text-accent-600"
              @click="openEdit"
            >
              {{ t('profile.edit') }}
            </button>
          </div>

          <div
            class="mt-3 grid grid-cols-1 gap-px overflow-hidden rounded-xl border border-slate-200 bg-slate-200 sm:grid-cols-2"
          >
            <div v-for="it in basic" :key="it.label" class="bg-white px-5 py-4">
              <p class="text-xs text-slate-400">{{ it.label }}</p>
              <p class="mt-1 text-sm text-slate-900">{{ it.value }}</p>
            </div>
          </div>
        </section>

        <!-- 账号安全 -->
        <section class="mt-8">
          <h2 class="text-sm font-medium text-slate-500">{{ t('profile.security') }}</h2>

          <div
            class="mt-3 flex items-center justify-between rounded-xl border border-slate-200 bg-white px-5 py-4"
          >
            <div>
              <p class="text-sm text-slate-900">{{ t('profile.password') }}</p>
              <p class="mt-1 text-xs text-slate-400">{{ t('profile.passwordHint') }}</p>
            </div>
            <button
              class="rounded-full border border-slate-200 px-4 py-1.5 text-xs text-slate-600 transition hover:border-accent-300 hover:text-accent-600"
              @click="openPassword"
            >
              {{ t('profile.changePassword') }}
            </button>
          </div>
        </section>
      </template>
    </main>

    <!-- 编辑资料 -->
    <n-modal v-model:show="editShow" preset="card" class="max-w-[460px]" :title="t('profile.edit')">
      <div class="space-y-4">
        <label class="block space-y-1 text-sm">
          <span class="text-slate-500">{{ t('settings.nickname') }}</span>
          <n-input v-model:value="form.nickname" :maxlength="30" show-count />
        </label>

        <label class="block space-y-1 text-sm">
          <span class="text-slate-500">{{ t('profile.gender') }}</span>
          <n-select v-model:value="form.gender" :options="genderOptions" />
        </label>

        <label class="block space-y-1 text-sm">
          <span class="text-slate-500">{{ t('profile.birthday') }}</span>
          <input
            v-model="form.birthday"
            type="date"
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-accent-500"
          />
        </label>

        <label class="block space-y-1 text-sm">
          <span class="text-slate-500">{{ t('profile.email') }}</span>
          <n-input v-model:value="form.email" placeholder="name@example.com" :maxlength="64" />
        </label>
      </div>

      <template #footer>
        <div class="flex justify-end gap-2">
          <button
            class="rounded-lg border border-slate-200 px-4 py-2 text-sm text-slate-600 transition hover:bg-slate-50"
            @click="editShow = false"
          >
            {{ t('profile.cancel') }}
          </button>
          <button
            class="rounded-lg bg-accent-500 px-4 py-2 text-sm font-medium text-white transition hover:bg-accent-600 disabled:opacity-60"
            :disabled="saving"
            @click="saveProfile"
          >
            {{ saving ? t('common.loading') : t('profile.save') }}
          </button>
        </div>
      </template>
    </n-modal>

    <!-- 修改密码 -->
    <n-modal
      v-model:show="pwdShow"
      preset="card"
      class="max-w-[420px]"
      :title="t('profile.changePassword')"
    >
      <div class="space-y-4">
        <label class="block space-y-1 text-sm">
          <span class="text-slate-500">{{ t('profile.oldPassword') }}</span>
          <n-input v-model:value="pwdForm.oldPassword" type="password" show-password-on="click" />
        </label>
        <label class="block space-y-1 text-sm">
          <span class="text-slate-500">{{ t('profile.newPassword') }}</span>
          <n-input v-model:value="pwdForm.newPassword" type="password" show-password-on="click" />
        </label>
        <label class="block space-y-1 text-sm">
          <span class="text-slate-500">{{ t('profile.confirmPassword') }}</span>
          <n-input
            v-model:value="pwdForm.confirmPassword"
            type="password"
            show-password-on="click"
          />
        </label>
      </div>

      <template #footer>
        <div class="flex justify-end gap-2">
          <button
            class="rounded-lg border border-slate-200 px-4 py-2 text-sm text-slate-600 transition hover:bg-slate-50"
            @click="pwdShow = false"
          >
            {{ t('profile.cancel') }}
          </button>
          <button
            class="rounded-lg bg-accent-500 px-4 py-2 text-sm font-medium text-white transition hover:bg-accent-600 disabled:opacity-60"
            :disabled="pwdSaving"
            @click="savePassword"
          >
            {{ pwdSaving ? t('common.loading') : t('profile.save') }}
          </button>
        </div>
      </template>
    </n-modal>
  </div>
</template>
