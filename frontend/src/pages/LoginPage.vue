<template>
  <div class="login-page">
    <el-card class="login-card" shadow="hover">
      <h2>登录 AI 实验平台</h2>
      <el-form :model="form" :rules="rules" ref="formRef" label-position="top">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" show-password placeholder="请输入密码" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="authStore.loading" class="w-full" @click="onSubmit">
            登录
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import type { FormInstance, FormRules } from 'element-plus'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const router = useRouter()
const route = useRoute()

const form = reactive({ username: '', password: '' })
const formRef = ref<FormInstance>()

const rules: FormRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

function onSubmit() {
  formRef.value?.validate(async (valid) => {
    if (!valid) return
    try {
      await authStore.login(form.username, form.password)
      const redirect = (route.query.redirect as string) || '/courses'
      router.replace(redirect)
      ElMessage.success('登录成功')
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '登录失败')
    }
  })
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #4f9dff 0%, #6a8bff 100%);
}

.login-card {
  width: 360px;
  padding: 24px 32px;
}

.w-full {
  width: 100%;
}
</style>
