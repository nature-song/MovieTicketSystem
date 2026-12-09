<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { NButton, NForm, NFormItem, NInput, type FormInst, type FormRules } from 'naive-ui'

import { useAdminStore } from '@/stores/admin'

const router = useRouter()
const route = useRoute()
const store = useAdminStore()

const formRef = ref<FormInst | null>(null)
const loading = ref(false)
const form = ref({ username: '', password: '' })

const rules: FormRules = {
  username: [{ required: true, message: '请输入账号', trigger: ['blur', 'input'] }],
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
    await store.login(form.value.username, form.value.password)
    const redirect = (route.query.redirect as string) || '/admin'
    await router.replace(redirect)
  } catch {
    // 错误提示由请求层统一处理
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="flex min-h-screen items-center justify-center bg-slate-900 px-6 py-12">
    <div class="w-full max-w-[380px]">
      <div class="mb-8 flex items-center gap-3">
        <div
          class="flex h-10 w-10 items-center justify-center rounded-lg bg-brand-600 text-base font-semibold text-white"
        >
          影
        </div>
        <div>
          <p class="text-sm font-semibold text-white">欣欣影院 管理后台</p>
          <p class="text-xs text-slate-400">仅限影院工作人员使用</p>
        </div>
      </div>

      <div class="rounded-2xl bg-white p-8 shadow-xl">
        <h1 class="text-lg font-semibold text-slate-900">管理员登录</h1>

        <n-form
          ref="formRef"
          :model="form"
          :rules="rules"
          class="mt-6"
          :show-label="false"
          @keyup.enter="handleLogin"
        >
          <n-form-item path="username">
            <n-input
              v-model:value="form.username"
              size="large"
              placeholder="管理员账号"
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
      </div>

      <p class="mt-6 text-center text-xs text-slate-500">
        <router-link to="/" class="hover:text-slate-300">返回观影首页</router-link>
      </p>
    </div>
  </div>
</template>
