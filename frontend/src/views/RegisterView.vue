<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import {
  NForm,
  NFormItem,
  NInput,
  useMessage,
  type FormInst,
  type FormRules,
} from 'naive-ui'

import { registerApi } from '@/api/auth'
import { setLocale } from '@/i18n'

const router = useRouter()
const message = useMessage()
const { t, locale } = useI18n()

const formRef = ref<FormInst | null>(null)
const loading = ref(false)
const form = ref({
  phone: '',
  nickname: '',
  password: '',
  confirmPassword: '',
})

const rules = computed<FormRules>(() => ({
  phone: [
    { required: true, message: t('register.phoneRequired'), trigger: ['blur', 'input'] },
    { pattern: /^1\d{10}$/, message: t('register.phoneInvalid'), trigger: 'blur' },
  ],
  nickname: [
    { required: true, message: t('register.nicknameRequired'), trigger: ['blur', 'input'] },
    { max: 20, message: t('register.nicknameMax'), trigger: 'blur' },
  ],
  password: [
    { required: true, message: t('register.passwordRequired'), trigger: ['blur', 'input'] },
    { min: 6, max: 20, message: t('register.passwordRule'), trigger: 'blur' },
  ],
  confirmPassword: [
    { required: true, message: t('register.confirmRequired'), trigger: ['blur', 'input'] },
    {
      validator: (_rule: unknown, value: string) => value === form.value.password,
      message: t('register.passwordMismatch'),
      trigger: ['blur', 'input'],
    },
  ],
}))

function toggleLocale() {
  setLocale(locale.value === 'zh-CN' ? 'en-US' : 'zh-CN')
}

async function handleRegister() {
  try {
    await formRef.value?.validate()
  } catch {
    return
  }

  loading.value = true
  try {
    await registerApi({
      phone: form.value.phone,
      password: form.value.password,
      nickname: form.value.nickname,
    })
    message.success(t('register.success'))
    await router.replace({ name: 'login', query: { phone: form.value.phone } })
  } catch {
    // 错误提示由请求层统一处理
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="relative flex min-h-screen items-center justify-center bg-ink-900 px-6 py-12">
    <div class="hero-glow pointer-events-none absolute inset-0"></div>
    <button
      class="absolute right-6 top-6 z-10 rounded-lg px-2 py-1 text-xs text-white/50 transition hover:bg-white/10 hover:text-white"
      @click="toggleLocale"
    >
      {{ locale === 'zh-CN' ? 'EN' : '中文' }}
    </button>
    <div class="relative w-full max-w-[400px] rounded-2xl bg-white p-8 shadow-[0_24px_70px_rgba(0,0,0,0.45)]">
      <div class="mb-8 flex items-center gap-3">
        <div
          class="flex h-10 w-10 items-center justify-center rounded-lg bg-accent-500 text-base font-semibold text-white"
        >
          影
        </div>
        <div>
          <p class="text-sm font-semibold text-slate-900">{{ t('app.name') }}</p>
          <p class="text-xs text-slate-400">{{ t('app.tagline') }}</p>
        </div>
      </div>

      <h1 class="text-xl font-semibold text-slate-900">{{ t('register.title') }}</h1>
      <p class="mt-1 text-sm text-slate-500">{{ t('register.subtitle') }}</p>

      <n-form
        ref="formRef"
        :model="form"
        :rules="rules"
        class="mt-6"
        :show-label="false"
        @keyup.enter="handleRegister"
      >
        <n-form-item path="phone">
          <n-input
            v-model:value="form.phone"
            size="large"
            :placeholder="t('register.phone')"
            :maxlength="11"
            clearable
          />
        </n-form-item>
        <n-form-item path="nickname">
          <n-input
            v-model:value="form.nickname"
            size="large"
            :placeholder="t('register.nickname')"
            :maxlength="20"
            clearable
          />
        </n-form-item>
        <n-form-item path="password">
          <n-input
            v-model:value="form.password"
            type="password"
            size="large"
            :placeholder="t('register.password')"
            show-password-on="click"
          />
        </n-form-item>
        <n-form-item path="confirmPassword">
          <n-input
            v-model:value="form.confirmPassword"
            type="password"
            size="large"
            :placeholder="t('register.confirmPassword')"
            show-password-on="click"
          />
        </n-form-item>
      </n-form>

      <button
        type="button"
        class="mt-1 flex h-11 w-full items-center justify-center rounded-lg bg-accent-500 text-sm font-semibold text-white transition hover:bg-accent-600 disabled:cursor-not-allowed disabled:opacity-60"
        :disabled="loading"
        @click="handleRegister"
      >
        {{ loading ? t('common.loading') : t('register.submit') }}
      </button>

      <p class="mt-6 text-center text-sm text-slate-500">
        {{ t('register.hasAccount') }}
        <router-link to="/login" class="ml-1 text-accent-600 hover:underline">
          {{ t('register.goLogin') }}
        </router-link>
      </p>
    </div>
  </div>
</template>
