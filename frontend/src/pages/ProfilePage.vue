<template>
  <div class="page" v-loading="loading">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>个人信息</span>
          <el-button type="primary" link @click="editing = !editing">
            {{ editing ? '取消' : '编辑' }}
          </el-button>
        </div>
      </template>

      <el-form :model="form" label-width="100px" :disabled="!editing">
        <el-form-item label="用户名">
          <el-input v-model="form.username" disabled />
        </el-form-item>
        <el-form-item label="姓名">
          <el-input v-model="form.full_name" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" placeholder="留空则不修改" />
        </el-form-item>
      </el-form>

      <div class="actions" v-if="editing">
        <el-button @click="editing = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="save">保存</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref, watchEffect } from 'vue'
import { ElMessage } from 'element-plus'
import http from '@/api/http'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const loading = ref(false)
const saving = ref(false)
const editing = ref(false)

const form = reactive({
  username: '',
  full_name: '',
  email: '',
  password: ''
})

watchEffect(() => {
  if (authStore.user) {
    form.username = authStore.user.username
    form.full_name = authStore.user.full_name || ''
    form.email = authStore.user.email || ''
  }
})

async function save() {
  if (!authStore.user) return
  saving.value = true
  try {
    await http.patch(`/users/${authStore.user.id}`, {
      full_name: form.full_name,
      email: form.email,
      password: form.password || undefined
    })
    ElMessage.success('更新成功')
    editing.value = false
    form.password = ''
    await authStore.fetchMe()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '更新失败')
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.page {
  background: #fff;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 12px 24px rgba(31, 45, 61, 0.08);
  max-width: 640px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 16px;
}
</style>
