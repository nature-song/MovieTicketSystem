<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { NButton, NInput, NModal, NSelect, useMessage } from 'naive-ui'

import {
  createAdmin,
  listAdmins,
  resetAdminPassword,
  type AdminSavePayload,
} from '@/api/admin/account'
import { listCinemas } from '@/api/admin/cinema'
import { useAdminStore } from '@/stores/admin'
import type { CinemaVO } from '@/types/admin'
import type { AdminVO } from '@/types/api'

const message = useMessage()
const store = useAdminStore()
const isSuper = computed(() => store.admin?.role === 2)

const rows = ref<AdminVO[]>([])
const cinemas = ref<CinemaVO[]>([])
const loading = ref(false)

const cinemaOptions = computed(() => cinemas.value.map((c) => ({ label: c.name, value: c.id })))
const roleOptions = [
  { label: '影院管理员', value: 1 },
  { label: '超级管理员', value: 2 },
]

async function load() {
  loading.value = true
  try {
    const [admins, cinemaList] = await Promise.all([listAdmins(), listCinemas()])
    rows.value = admins
    cinemas.value = cinemaList
  } catch {
    rows.value = []
  } finally {
    loading.value = false
  }
}

onMounted(load)

// 登录态由 Pinia 从本地存储恢复，可能晚于组件挂载，恢复后补加载一次
watch(isSuper, (value) => {
  if (value && rows.value.length === 0) {
    void load()
  }
})

/* ---------------- 新增 ---------------- */
const showModal = ref(false)
const saving = ref(false)
const form = reactive<AdminSavePayload>({
  username: '',
  password: '',
  realName: '',
  role: 1,
  cinemaId: null,
})

function openCreate() {
  Object.assign(form, { username: '', password: '', realName: '', role: 1, cinemaId: null })
  showModal.value = true
}

async function save() {
  if (!form.username.trim() || !form.password || !form.realName.trim()) {
    message.warning('请填写账号、密码与姓名')
    return
  }
  if (form.role === 1 && !form.cinemaId) {
    message.warning('影院管理员必须指定所属影院')
    return
  }
  saving.value = true
  try {
    await createAdmin({ ...form, cinemaId: form.role === 2 ? null : form.cinemaId })
    message.success('管理员已创建')
    showModal.value = false
    await load()
  } catch {
    // 错误由请求层提示
  } finally {
    saving.value = false
  }
}

/* ---------------- 重置密码 ---------------- */
const pwdShow = ref(false)
const pwdSaving = ref(false)
const pwdTarget = ref<AdminVO | null>(null)
const pwdValue = ref('')

function openReset(a: AdminVO) {
  pwdTarget.value = a
  pwdValue.value = ''
  pwdShow.value = true
}

async function savePwd() {
  if (!pwdTarget.value || pwdValue.value.length < 6) {
    message.warning('密码长度为 6 到 20 位')
    return
  }
  pwdSaving.value = true
  try {
    await resetAdminPassword(pwdTarget.value.id, pwdValue.value)
    message.success('密码已重置')
    pwdShow.value = false
  } catch {
    // 错误由请求层提示
  } finally {
    pwdSaving.value = false
  }
}
</script>

<template>
  <div>
    <div v-if="!isSuper" class="rounded-xl border border-slate-200 bg-white px-6 py-10 text-center text-sm text-slate-400">
      仅超级管理员可以管理管理员账号
    </div>

    <template v-else>
      <div class="flex items-center justify-between">
        <p class="text-sm text-slate-500">超级管理员可查看全部影院，影院管理员只能管理自己影院</p>
        <n-button type="primary" @click="openCreate">新增管理员</n-button>
      </div>

      <div class="mt-4 overflow-hidden rounded-xl border border-slate-200 bg-white">
        <table class="w-full text-sm">
          <thead class="border-b border-slate-200 bg-slate-50 text-left text-xs text-slate-500">
            <tr>
              <th class="px-3 py-3 font-medium">账号</th>
              <th class="px-3 py-3 font-medium">姓名</th>
              <th class="px-3 py-3 font-medium">角色</th>
              <th class="px-3 py-3 font-medium">所属影院</th>
              <th class="px-3 py-3 text-right font-medium">操作</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100">
            <tr v-if="loading">
              <td colspan="5" class="px-3 py-10 text-center text-slate-400">加载中…</td>
            </tr>
            <tr v-else-if="rows.length === 0">
              <td colspan="5" class="px-3 py-10 text-center text-slate-400">暂无管理员</td>
            </tr>
            <tr v-for="a in rows" :key="a.id" class="hover:bg-slate-50/60">
              <td class="px-3 py-2 font-medium text-slate-900">{{ a.username }}</td>
              <td class="px-3 py-2 text-slate-600">{{ a.realName }}</td>
              <td class="px-3 py-2">
                <span class="rounded-full bg-slate-100 px-2 py-0.5 text-xs text-slate-600">
                  {{ a.role === 2 ? '超级管理员' : '影院管理员' }}
                </span>
              </td>
              <td class="px-3 py-2 text-slate-500">{{ a.cinemaName || '全部影院' }}</td>
              <td class="px-3 py-2 text-right">
                <button class="text-xs text-brand-600 hover:underline" @click="openReset(a)">重置密码</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <n-modal v-model:show="showModal" preset="card" class="max-w-[480px]" title="新增管理员">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <label class="text-sm space-y-1">
            <span class="text-slate-500">登录账号 *</span>
            <n-input v-model:value="form.username" />
          </label>
          <label class="text-sm space-y-1">
            <span class="text-slate-500">初始密码 *</span>
            <n-input v-model:value="form.password" type="password" show-password-on="click" />
          </label>
          <label class="text-sm space-y-1">
            <span class="text-slate-500">姓名 *</span>
            <n-input v-model:value="form.realName" />
          </label>
          <label class="text-sm space-y-1">
            <span class="text-slate-500">角色</span>
            <n-select v-model:value="form.role" :options="roleOptions" />
          </label>
          <label v-if="form.role === 1" class="text-sm space-y-1 sm:col-span-2">
            <span class="text-slate-500">所属影院 *</span>
            <n-select v-model:value="form.cinemaId" :options="cinemaOptions" />
          </label>
        </div>
        <template #footer>
          <div class="flex justify-end gap-2">
            <n-button @click="showModal = false">取消</n-button>
            <n-button type="primary" :loading="saving" @click="save">创建</n-button>
          </div>
        </template>
      </n-modal>

      <n-modal v-model:show="pwdShow" preset="card" class="max-w-[380px]" title="重置密码">
        <p class="text-sm text-slate-500">账号：{{ pwdTarget?.username }}（{{ pwdTarget?.realName }}）</p>
        <label class="mt-4 block text-sm space-y-1">
          <span class="text-slate-500">新密码</span>
          <n-input v-model:value="pwdValue" type="password" show-password-on="click" placeholder="6-20 位" />
        </label>
        <template #footer>
          <div class="flex justify-end gap-2">
            <n-button @click="pwdShow = false">取消</n-button>
            <n-button type="primary" :loading="pwdSaving" @click="savePwd">确认重置</n-button>
          </div>
        </template>
      </n-modal>
    </template>
  </div>
</template>
