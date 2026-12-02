<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { NButton, NForm, NFormItem, NInput, type FormInst, type FormRules } from 'naive-ui'

import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const store = useUserStore()

const formRef = ref<FormInst | null>(null)
const loading = ref(false)
const form = ref({
  phone: (route.query.phone as string) || '',
  password: '',
})

const rules: FormRules = {
  phone: [
    { required: true, message: '请输入手机号', trigger: ['blur', 'input'] },
    { pattern: /^1\d{10}$/, message: '请输入 11 位手机号', trigger: 'blur' },
  ],
  password: [{ required: true, message: '请输入密码', trigger: ['blur', 'input'] }],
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
  <div class="flex min-h-screen items-center justify-center bg-slate-50 px-6 py-12">
    <div class="w-full max-w-[400px] rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
      <div class="mb-8 flex items-center gap-3">
        <div
          class="flex h-10 w-10 items-center justify-center rounded-lg bg-brand-600 text-base font-semibold text-white"
        >
          影
        </div>
        <div>
          <p class="text-sm font-semibold text-slate-900">星轶影城</p>
          <p class="text-xs text-slate-400">在线选座购票</p>
        </div>
      </div>

      <h1 class="text-xl font-semibold text-slate-900">登录</h1>
      <p class="mt-1 text-sm text-slate-500">使用手机号和密码登录</p>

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
            placeholder="手机号"
            :maxlength="11"
            clearable
          />
        </n-form-item>
        <n-form-item path="password">
          <n-input
            v-model:value="form.password"
            type="password"
            size="large"
            placeholder="密码"
            show-password-on="click"
          />
        </n-form-item>
      </n-form>

      <n-button
        type="primary"
        size="large"
        block
        :loading="loading"
        class="mt-1"
        @click="handleLogin"
      >
        登录
      </n-button>

      <p class="mt-6 text-center text-sm text-slate-500">
        还没有账号？
        <router-link to="/register" class="ml-1 text-brand-600 hover:underline">
          立即注册
        </router-link>
      </p>
    </div>
  </div>
</template>
