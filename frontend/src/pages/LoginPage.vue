<template>
  <div class="login-page">
    <div class="login-background">
      <div class="login-container">
        <div class="login-header">
          <h1 class="login-title">医学人工智能零基础实战</h1>
          <p class="login-subtitle">杭州医学院 AI 实验平台</p>
        </div>

        <div class="login-card">
          <h2 class="card-title">登录系统</h2>
          <el-form :model="form" :rules="rules" ref="formRef" label-position="top">
            <el-form-item label="用户名" prop="username">
              <el-input
                v-model="form.username"
                placeholder="请输入用户名"
                size="large"
                prefix-icon="User"
              />
            </el-form-item>
            <el-form-item label="密码" prop="password">
              <el-input
                v-model="form.password"
                show-password
                placeholder="请输入密码"
                size="large"
                prefix-icon="Lock"
              />
            </el-form-item>
            <el-form-item>
              <el-button
                type="primary"
                :loading="authStore.loading"
                class="w-full login-btn"
                size="large"
                @click="onSubmit"
              >
                登录
              </el-button>
            </el-form-item>
          </el-form>

          <div class="login-footer">
            <p>联系教师: 孙冠群 | 邮箱: sun.guanqun@hmc.edu.cn</p>
          </div>
        </div>

        <div class="login-info">
          <div class="info-card">
            <h3>课程特色</h3>
            <ul>
              <li>16周系统化学习路径</li>
              <li>医学AI实战案例</li>
              <li>零基础友好教学</li>
              <li>专业教师指导</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import type { FormInstance, FormRules } from 'element-plus'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { User, Lock } from '@element-plus/icons-vue'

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
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  position: relative;
  overflow: hidden;
}

.login-page::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #2c5aa0, #3a6bc0, #2c5aa0);
}

.login-background {
  width: 100%;
  max-width: 1200px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 24px;
}

.login-container {
  display: grid;
  grid-template-columns: 1fr 400px;
  gap: 60px;
  align-items: center;
  width: 100%;
}

.login-header {
  text-align: left;
  margin-bottom: 0;
}

.login-title {
  font-size: 3rem;
  font-weight: 700;
  color: #2c5aa0;
  margin-bottom: 16px;
  line-height: 1.2;
  letter-spacing: -0.5px;
}

.login-subtitle {
  font-size: 1.4rem;
  color: #495057;
  font-weight: 500;
  margin-bottom: 24px;
}

.login-card {
  background: #fff;
  border-radius: 16px;
  padding: 40px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  border: 1px solid #e9ecef;
  backdrop-filter: blur(10px);
}

.card-title {
  font-size: 1.8rem;
  font-weight: 600;
  color: #2c5aa0;
  margin-bottom: 32px;
  text-align: center;
}

:deep(.el-form-item__label) {
  font-weight: 600;
  color: #495057;
  margin-bottom: 8px;
}

:deep(.el-input__wrapper) {
  border-radius: 8px;
  border: 2px solid #e9ecef;
  transition: all 0.3s ease;
  background: #f8f9fa;
}

:deep(.el-input__wrapper:hover) {
  border-color: #2c5aa0;
  background: #fff;
}

:deep(.el-input__wrapper.is-focus) {
  border-color: #2c5aa0;
  box-shadow: 0 0 0 2px rgba(44, 90, 160, 0.1);
  background: #fff;
}

.login-btn {
  background: linear-gradient(135deg, #2c5aa0, #3a6bc0);
  border: none;
  border-radius: 8px;
  padding: 12px 24px;
  font-weight: 600;
  font-size: 1rem;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(44, 90, 160, 0.2);
}

.login-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(44, 90, 160, 0.3);
}

.login-footer {
  text-align: center;
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid #e9ecef;
}

.login-footer p {
  color: #6c757d;
  font-size: 0.9rem;
  margin: 0;
}

.login-info {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.info-card {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
  border: 1px solid #e9ecef;
}

.info-card h3 {
  color: #2c5aa0;
  font-size: 1.3rem;
  font-weight: 600;
  margin-bottom: 16px;
}

.info-card ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.info-card li {
  padding: 8px 0;
  color: #495057;
  position: relative;
  padding-left: 20px;
}

.info-card li::before {
  content: '✓';
  position: absolute;
  left: 0;
  color: #28a745;
  font-weight: 600;
}

.w-full {
  width: 100%;
}

/* Responsive Design */
@media (max-width: 768px) {
  .login-container {
    grid-template-columns: 1fr;
    gap: 40px;
  }

  .login-title {
    font-size: 2.2rem;
  }

  .login-subtitle {
    font-size: 1.2rem;
  }

  .login-card {
    padding: 32px 24px;
  }
}
</style>
