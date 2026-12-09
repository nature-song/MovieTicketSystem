<script setup lang="ts">
import { computed, nextTick, onMounted, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink } from 'vue-router'
import { NInput, NModal, NSelect, NSkeleton, useMessage } from 'naive-ui'

import { getMemberProgress } from '@/api/member'
import { getOrderCounts } from '@/api/order'
import { changePassword, getProfile, updateProfile } from '@/api/user'
import AppHeader from '@/components/AppHeader.vue'
import { useUserStore } from '@/stores/user'
import type { MemberProgressVO, OrderStatusCountVO, UserProfileVO } from '@/types/api'

const store = useUserStore()
const message = useMessage()
const { t } = useI18n()

const loading = ref(true)
const progress = ref<MemberProgressVO | null>(null)
const counts = ref<OrderStatusCountVO[]>([])
const profile = ref<UserProfileVO | null>(null)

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
        <!-- 会员卡片 -->
        <section
          v-if="progress"
          class="mt-6 rounded-2xl bg-gradient-to-br from-ink-800 to-ink-950 p-6 text-white ring-1 ring-white/10"
        >
          <div class="flex items-start justify-between">
            <div>
              <p class="text-xs text-white/60">{{ t('settings.currentLevel') }}</p>
              <p class="mt-1 text-xl font-semibold">{{ progress.currentLevel.levelName }}</p>
            </div>
            <div class="text-right">
              <p class="text-xs text-white/60">{{ t('settings.points') }}</p>
              <p class="mt-1 text-xl font-semibold">{{ store.user?.points ?? 0 }}</p>
            </div>
          </div>

          <div class="mt-6">
            <div class="flex items-baseline justify-between text-xs text-white/70">
              <span>{{ t('settings.totalConsume', { amount: `¥${progress.totalConsume}` }) }}</span>
              <span v-if="progress.nextLevel">
                {{
                  t('settings.toNext', {
                    level: progress.nextLevel.levelName,
                    amount: `¥${progress.remainingAmount}`,
                  })
                }}
              </span>
              <span v-else>{{ t('settings.maxLevel') }}</span>
            </div>

            <div class="mt-2 h-2 overflow-hidden rounded-full bg-white/20">
              <div
                class="h-full rounded-full bg-accent-500 transition-all duration-1000 ease-out"
                :style="{ width: barWidth + '%' }"
              ></div>
            </div>

            <div class="mt-1.5 flex justify-between text-[11px] text-white/50">
              <span>¥{{ progress.currentThreshold }}</span>
              <span v-if="progress.nextThreshold !== null">¥{{ progress.nextThreshold }}</span>
            </div>
          </div>

          <div class="mt-5 flex flex-wrap gap-6 border-t border-white/15 pt-4 text-xs text-white/70">
            <span>
              {{ t('settings.discount', { rate: (progress.currentLevel.discountRate * 10).toFixed(1) }) }}
            </span>
            <span>{{ t('settings.pointRate', { rate: progress.currentLevel.pointRate }) }}</span>
            <span>
              {{
                progress.nextLevel
                  ? t('settings.nextLevel', { level: progress.nextLevel.levelName })
                  : t('settings.alreadyMax')
              }}
            </span>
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
