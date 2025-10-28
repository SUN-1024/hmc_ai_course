<template>
  <div class="feedback-page">
    <div class="page-header">
      <h1>意见反馈</h1>
      <p class="page-description">
        我们重视您的反馈，这将帮助我们不断改进课程平台。
        请填写以下表单，我们会尽快处理您的反馈。
      </p>
    </div>

    <div class="feedback-content">
      <FeedbackForm />
    </div>

    <div class="contact-info">
      <el-card class="contact-card">
        <template #header>
          <div class="contact-header">
            <h3>联系方式</h3>
          </div>
        </template>
        <div class="contact-details">
          <div class="contact-item">
            <el-icon><User /></el-icon>
            <span>课程负责人：孙冠群</span>
          </div>
          <div class="contact-item">
            <el-icon><Message /></el-icon>
            <span>邮箱：sun.guanqun@hmc.edu.cn</span>
          </div>
          <div class="contact-item">
            <el-icon><School /></el-icon>
            <span>单位：杭州医学院 信息工程学院实验教学中心</span>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { User, Message, School } from '@element-plus/icons-vue'
import FeedbackForm from '@/components/FeedbackForm.vue'
</script>

<style scoped>
.feedback-page {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-header h1 {
  margin: 0 0 16px 0;
  font-size: 2rem;
  color: #2c3e50;
}

.page-description {
  margin: 0;
  color: #606266;
  font-size: 16px;
  line-height: 1.6;
}

.feedback-content {
  margin-bottom: 40px;
}

.contact-info {
  max-width: 400px;
  margin: 0 auto;
}

.contact-header {
  text-align: center;
}

.contact-header h3 {
  margin: 0;
  color: #2c3e50;
}

.contact-details {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.contact-item {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #606266;
}

.contact-item .el-icon {
  color: #409eff;
  font-size: 18px;
}

@media (max-width: 768px) {
  .feedback-page {
    padding: 16px;
  }

  .page-header h1 {
    font-size: 1.5rem;
  }

  .page-description {
    font-size: 14px;
  }
}
</style>