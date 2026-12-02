<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  NButton,
  NForm,
  NFormItem,
  NInput,
  useMessage,
  type FormInst,
  type FormRules,
} from 'naive-ui'

import { registerApi } from '@/api/auth'

const router = useRouter()
const message = useMessage()

const formRef = ref<FormInst | null>(null)
const loading = ref(false)
const form = ref({
  phone: '',
  nickname: '',
  password: '',
  confirmPassword: '',
})

const rules: FormRules = {
  phone: [
    { required: true, message: '请输入手机号', trigger: ['blur', 'input'] },
    { pattern: /^1\d{10}$/, message: '请输入 11 位手机号', trigger: 'blur' },
  ],
  nickname: [
    { required: true, message: '请输入昵称', trigger: ['blur', 'input'] },
    { max: 20, message: '昵称不超过 20 个字', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请设置密码', trigger: ['blur', 'input'] },
    { min: 6, max: 20, message: '密码长度为 6 到 20 位', trigger: 'blur' },
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: ['blur', 'input'] },
    {
      validator: (_rule: unknown, value: string) => value === form.value.password,
      message: '两次输入的密码不一致',
      trigger: ['blur', 'input'],
    },
  ],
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
    message.success('注册成功，请登录')
    await router.replace({ name: 'login', query: { phone: form.value.phone } })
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

      <h1 class="text-xl font-semibold text-slate-900">注册</h1>
      <p class="mt-1 text-sm text-slate-500">注册后即可在线选座购票</p>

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
            placeholder="手机号"
            :maxlength="11"
            clearable
          />
        </n-form-item>
        <n-form-item path="nickname">
          <n-input
            v-model:value="form.nickname"
            size="large"
            placeholder="昵称"
            :maxlength="20"
            clearable
          />
        </n-form-item>
        <n-form-item path="password">
          <n-input
            v-model:value="form.password"
            type="password"
            size="large"
            placeholder="设置密码（6-20 位）"
            show-password-on="click"
          />
        </n-form-item>
        <n-form-item path="confirmPassword">
          <n-input
            v-model:value="form.confirmPassword"
            type="password"
            size="large"
            placeholder="确认密码"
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
        @click="handleRegister"
      >
        注册
      </n-button>

      <p class="mt-6 text-center text-sm text-slate-500">
        已有账号？
        <router-link to="/login" class="ml-1 text-brand-600 hover:underline">
          去登录
        </router-link>
      </p>
    </div>
  </div>
</template>
