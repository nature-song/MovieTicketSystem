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
const form = ref({ phone: '', password: '' })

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
    // 错误提示已由请求层统一处理
  } finally {
    loading.value = false
  }
}

function fillDemo(phone: string) {
  form.value.phone = phone
  form.value.password = '123456'
}
</script>

<template>
  <div class="flex min-h-screen bg-slate-50">
    <!-- 左侧品牌区 -->
    <section
      class="brand-glow relative hidden overflow-hidden bg-gradient-to-br from-brand-700 via-brand-800 to-slate-900 lg:flex lg:w-[55%] lg:flex-col lg:justify-between lg:p-14"
    >
      <div class="relative z-10 flex items-center gap-3">
        <div
          class="flex h-11 w-11 items-center justify-center rounded-xl bg-white/15 text-xl font-bold text-white backdrop-blur"
        >
          影
        </div>
        <span class="text-lg font-semibold tracking-wide text-white">星轶影城</span>
      </div>

      <div class="relative z-10 max-w-lg">
        <h1 class="text-4xl font-bold leading-snug text-white">
          把每一场电影<br />都订在今天
        </h1>
        <p class="mt-5 text-base leading-relaxed text-white/70">
          在线选座、实时余票、会员积分与优惠券，影院排片与经营数据一站式管理。
        </p>

        <div class="mt-10 grid grid-cols-3 gap-6 border-t border-white/15 pt-8">
          <div>
            <p class="text-2xl font-semibold text-white">3</p>
            <p class="mt-1 text-sm text-white/60">家影院</p>
          </div>
          <div>
            <p class="text-2xl font-semibold text-white">18</p>
            <p class="mt-1 text-sm text-white/60">个影厅</p>
          </div>
          <div>
            <p class="text-2xl font-semibold text-white">7 天</p>
            <p class="mt-1 text-sm text-white/60">可排场次</p>
          </div>
        </div>
      </div>

      <p class="relative z-10 text-xs text-white/40">
        数据库系统实践 · 影院订票管理系统 · 8208240230 宋子谦
      </p>
    </section>

    <!-- 右侧表单区 -->
    <section class="flex flex-1 items-center justify-center px-6 py-12">
      <div class="w-full max-w-[400px]">
        <div class="mb-8 lg:hidden">
          <div
            class="mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-brand-600 text-xl font-bold text-white"
          >
            影
          </div>
          <h1 class="text-2xl font-bold text-slate-900">星轶影城</h1>
        </div>

        <h2 class="text-2xl font-bold text-slate-900">欢迎回来</h2>
        <p class="mt-2 text-sm text-slate-500">登录后即可选座购票、查看订单</p>

        <n-form
          ref="formRef"
          :model="form"
          :rules="rules"
          class="mt-8"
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
          class="mt-2"
          @click="handleLogin"
        >
          登 录
        </n-button>

        <div class="mt-6 rounded-xl bg-slate-100 p-4">
          <p class="text-xs font-medium text-slate-500">演示账号（点击填入）</p>
          <div class="mt-2 flex flex-wrap gap-2">
            <button
              v-for="p in ['13800000001', '13800000002', '13800000003']"
              :key="p"
              class="rounded-lg bg-white px-3 py-1.5 text-xs text-slate-600 shadow-sm transition hover:text-brand-600"
              @click="fillDemo(p)"
            >
              {{ p }}
            </button>
          </div>
          <p class="mt-2 text-xs text-slate-400">密码统一为 123456</p>
        </div>
      </div>
    </section>
  </div>
</template>
