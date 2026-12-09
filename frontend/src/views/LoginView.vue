<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'
import { NForm, NFormItem, NInput, type FormInst, type FormRules } from 'naive-ui'

import { setLocale } from '@/i18n'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const store = useUserStore()
const { t, locale } = useI18n()

const formRef = ref<FormInst | null>(null)
const loading = ref(false)
const form = ref({
  phone: (route.query.phone as string) || '',
  password: '',
})

const rules = computed<FormRules>(() => ({
  phone: [
    { required: true, message: t('login.phoneRequired'), trigger: ['blur', 'input'] },
    { pattern: /^1\d{10}$/, message: t('login.phoneInvalid'), trigger: 'blur' },
  ],
  password: [{ required: true, message: t('login.passwordRequired'), trigger: ['blur', 'input'] }],
}))

function toggleLocale() {
  setLocale(locale.value === 'zh-CN' ? 'en-US' : 'zh-CN')
}

async function handleLogin() {
  try {
    await formRef.value?.validate()
  } catch {
    return
  }

  loading.value = true
  try {
    await store.login(form.value.phone, form.value.password)
    const redirect = (route.query.redirect as string) || '/'
    await router.replace(redirect)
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

      <h1 class="text-xl font-semibold text-slate-900">{{ t('login.title') }}</h1>
      <p class="mt-1 text-sm text-slate-500">{{ t('login.subtitle') }}</p>

      <n-form
        ref="formRef"
        :model="form"
        :rules="rules"
        class="mt-6"
        :show-label="false"
        @keyup.enter="handleLogin"
      >
        <n-form-item path="phone">
          <n-input
            v-model:value="form.phone"
            size="large"
            :placeholder="t('login.phone')"
            :maxlength="11"
            clearable
          />
        </n-form-item>
        <n-form-item path="password">
          <n-input
            v-model:value="form.password"
            type="password"
            size="large"
            :placeholder="t('login.password')"
            show-password-on="click"
          />
        </n-form-item>
      </n-form>

      <button
        type="button"
        class="mt-1 flex h-11 w-full items-center justify-center rounded-lg bg-accent-500 text-sm font-semibold text-white transition hover:bg-accent-600 disabled:cursor-not-allowed disabled:opacity-60"
        :disabled="loading"
        @click="handleLogin"
      >
        {{ loading ? t('common.loading') : t('login.submit') }}
      </button>

      <p class="mt-6 text-center text-sm text-slate-500">
        {{ t('login.noAccount') }}
        <router-link to="/register" class="ml-1 text-accent-600 hover:underline">
          {{ t('login.goRegister') }}
        </router-link>
      </p>
    </div>
  </div>
</template>
