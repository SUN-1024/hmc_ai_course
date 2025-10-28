<template>
  <div class="feedback-form">
    <el-card class="feedback-card">
      <template #header>
        <div class="card-header">
          <h3>意见反馈</h3>
          <p class="subtitle">我们重视您的反馈，这将帮助我们改进课程平台</p>
        </div>
      </template>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
        @submit.prevent="submitFeedback"
      >
        <el-form-item label="姓名" prop="name">
          <el-input
            v-model="form.name"
            placeholder="请输入您的姓名"
            maxlength="100"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="邮箱" prop="email">
          <el-input
            v-model="form.email"
            placeholder="请输入您的邮箱地址"
            type="email"
          />
        </el-form-item>

        <el-form-item label="反馈类型" prop="feedback_type">
          <el-select
            v-model="form.feedback_type"
            placeholder="请选择反馈类型"
            style="width: 100%"
          >
            <el-option label="一般反馈" value="general" />
            <el-option label="功能建议" value="feature" />
            <el-option label="问题报告" value="bug" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>

        <el-form-item label="主题" prop="subject">
          <el-input
            v-model="form.subject"
            placeholder="请输入反馈主题"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="内容" prop="message">
          <el-input
            v-model="form.message"
            type="textarea"
            :rows="6"
            placeholder="请详细描述您的反馈内容..."
            maxlength="1000"
            show-word-limit
          />
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            :loading="loading"
            @click="submitFeedback"
          >
            提交反馈
          </el-button>
          <el-button @click="resetForm">
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- Success Dialog -->
    <el-dialog
      v-model="successDialogVisible"
      title="提交成功"
      width="400px"
      center
    >
      <div class="success-content">
        <el-icon size="48" color="#67C23A">
          <SuccessFilled />
        </el-icon>
        <p class="success-message">感谢您的反馈！我们会尽快处理。</p>
      </div>
      <template #footer>
        <el-button type="primary" @click="successDialogVisible = false">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { SuccessFilled } from '@element-plus/icons-vue'
import http from '@/api/http'

const formRef = ref<FormInstance>()
const loading = ref(false)
const successDialogVisible = ref(false)

const form = reactive({
  name: '',
  email: '',
  feedback_type: 'general',
  subject: '',
  message: ''
})

const rules: FormRules = {
  name: [
    { required: true, message: '请输入姓名', trigger: 'blur' },
    { min: 1, max: 100, message: '姓名长度在 1 到 100 个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ],
  feedback_type: [
    { required: true, message: '请选择反馈类型', trigger: 'change' }
  ],
  subject: [
    { required: true, message: '请输入反馈主题', trigger: 'blur' },
    { min: 1, max: 200, message: '主题长度在 1 到 200 个字符', trigger: 'blur' }
  ],
  message: [
    { required: true, message: '请输入反馈内容', trigger: 'blur' },
    { min: 1, max: 1000, message: '内容长度在 1 到 1000 个字符', trigger: 'blur' }
  ]
}

const submitFeedback = async () => {
  if (!formRef.value) return

  try {
    const valid = await formRef.value.validate()
    if (!valid) return

    loading.value = true

    await http.post('/feedback/submit', form)

    // Show success dialog
    successDialogVisible.value = true

    // Reset form
    resetForm()

  } catch (error: any) {
    console.error('Failed to submit feedback:', error)
    ElMessage.error('提交失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
}
</script>

<style scoped>
.feedback-form {
  max-width: 600px;
  margin: 0 auto;
}

.feedback-card {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.card-header {
  text-align: center;
}

.card-header h3 {
  margin: 0 0 8px 0;
  font-size: 1.5rem;
  color: #2c3e50;
}

.subtitle {
  margin: 0;
  color: #606266;
  font-size: 14px;
}

.success-content {
  text-align: center;
  padding: 20px 0;
}

.success-message {
  margin: 16px 0 0 0;
  color: #606266;
  font-size: 16px;
}

@media (max-width: 768px) {
  .feedback-form {
    padding: 0 16px;
  }

  .feedback-card {
    margin: 16px 0;
  }
}
</style>