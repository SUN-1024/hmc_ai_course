<template>
  <div class="assignment-submit-page">
    <el-page-header @back="$router.back()" content="作业提交" />
    
    <el-card v-if="loading" v-loading="loading" style="min-height: 400px" />
    
    <template v-else-if="assignment">
      <!-- Assignment Details -->
      <el-card class="assignment-details" shadow="hover">
        <template #header>
          <div class="card-header">
            <h2>{{ assignment.title }}</h2>
            <el-tag v-if="isOverdue" type="danger">已截止</el-tag>
            <el-tag v-else-if="assignment.due_at" type="warning">
              {{ formatDueDate(assignment.due_at) }}
            </el-tag>
          </div>
        </template>
        
        <div class="assignment-info">
          <el-descriptions :column="2" border>
            <el-descriptions-item label="满分">
              {{ assignment.max_score }} 分
            </el-descriptions-item>
            <el-descriptions-item label="截止时间">
              {{ assignment.due_at ? new Date(assignment.due_at).toLocaleString('zh-CN') : '无截止时间' }}
            </el-descriptions-item>
            <el-descriptions-item label="允许文件类型">
              {{ assignment.allowed_types }}
            </el-descriptions-item>
            <el-descriptions-item label="文件大小限制">
              {{ formatFileSize(assignment.allowed_size_bytes) }}
            </el-descriptions-item>
            <el-descriptions-item label="剩余提交次数" :span="2">
              <el-tag :type="remainingAttempts > 0 ? 'success' : 'danger'">
                {{ remainingAttempts }} / {{ maxAttempts }}
              </el-tag>
            </el-descriptions-item>
          </el-descriptions>
          
          <div v-if="assignment.description_md" class="description">
            <h3>作业要求</h3>
            <div v-html="marked.parse(assignment.description_md)" class="markdown-content"></div>
          </div>
        </div>
      </el-card>

      <!-- File Upload -->
      <el-card v-if="!isOverdue && remainingAttempts > 0" class="upload-section" shadow="hover">
        <template #header>
          <h3>提交作业</h3>
        </template>
        
        <el-form :model="submitForm" label-width="100px">
          <el-form-item label="选择文件">
            <el-upload
              ref="uploadRef"
              :auto-upload="false"
              :on-change="handleFileChange"
              :on-remove="handleFileRemove"
              :file-list="fileList"
              :accept="assignment.allowed_types"
              :limit="10"
              drag
              multiple
            >
              <el-icon class="el-icon--upload"><upload-filled /></el-icon>
              <div class="el-upload__text">
                拖拽文件到此处或<em>点击上传</em>
              </div>
              <template #tip>
                <div class="el-upload__tip">
                  支持文件类型: {{ assignment.allowed_types }}，单个文件最大 {{ formatFileSize(assignment.allowed_size_bytes) }}
                </div>
              </template>
            </el-upload>
          </el-form-item>
          
          <el-form-item label="备注">
            <el-input
              v-model="submitForm.comment"
              type="textarea"
              :rows="4"
              placeholder="请输入提交备注（可选）"
            />
          </el-form-item>
          
          <el-form-item>
            <el-button
              type="primary"
              :loading="uploading"
              :disabled="fileList.length === 0"
              @click="handleSubmit"
            >
              提交作业
            </el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </el-card>

      <el-alert v-else-if="isOverdue" type="error" :closable="false" show-icon>
        作业已截止，无法提交
      </el-alert>
      
      <el-alert v-else-if="remainingAttempts === 0" type="error" :closable="false" show-icon>
        已达到最大提交次数限制
      </el-alert>

      <!-- Submission History -->
      <el-card class="history-section" shadow="hover">
        <template #header>
          <h3>提交历史</h3>
        </template>
        
        <el-empty v-if="submissions.length === 0" description="暂无提交记录" />
        
        <el-timeline v-else>
          <el-timeline-item
            v-for="submission in submissions"
            :key="submission.id"
            :timestamp="new Date(submission.submitted_at).toLocaleString('zh-CN')"
            placement="top"
          >
            <el-card>
              <div class="submission-item">
                <div class="submission-header">
                  <el-tag>版本 {{ submission.version }}</el-tag>
                  <el-tag :type="getStatusType(submission.status)">
                    {{ getStatusText(submission.status) }}
                  </el-tag>
                  <el-tag v-if="submission.grade" type="success">
                    得分: {{ submission.grade.score ?? '-' }} / {{ assignment.max_score }}
                  </el-tag>
                </div>
                
                <div v-if="submission.comment" class="submission-comment">
                  <strong>备注:</strong> {{ submission.comment }}
                </div>
                
                <div class="submission-files">
                  <strong>提交文件:</strong>
                  <el-tag
                    v-for="file in submission.files"
                    :key="file.id"
                    class="file-tag"
                    @click="downloadFile(submission.id, file.id)"
                  >
                    <el-icon><document /></el-icon>
                    {{ file.file_name }} ({{ formatFileSize(file.size_bytes) }})
                  </el-tag>
                </div>
                
                <div v-if="submission.grade?.feedback_md" class="submission-feedback">
                  <strong>教师反馈:</strong>
                  <div v-html="marked.parse(submission.grade.feedback_md)" class="markdown-content"></div>
                </div>
                
                <div v-if="canDeleteSubmission(submission)" class="submission-actions">
                  <el-button
                    type="danger"
                    size="small"
                    @click="handleDeleteSubmission(submission.id)"
                  >
                    删除并重新提交
                  </el-button>
                </div>
              </div>
            </el-card>
          </el-timeline-item>
        </el-timeline>
      </el-card>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox, type UploadFile, type UploadInstance } from 'element-plus'
import { UploadFilled, Document } from '@element-plus/icons-vue'
import { marked } from 'marked'
import http from '@/api/http'
import type { Assignment, Submission } from '@/types'

const route = useRoute()
const router = useRouter()
const assignmentId = computed(() => Number(route.params.id))

const loading = ref(false)
const uploading = ref(false)
const assignment = ref<Assignment | null>(null)
const submissions = ref<Submission[]>([])
const uploadRef = ref<UploadInstance>()
const fileList = ref<UploadFile[]>([])

const submitForm = ref({
  comment: ''
})

const maxAttempts = ref(3)

const isOverdue = computed(() => {
  if (!assignment.value?.due_at) return false
  return new Date() > new Date(assignment.value.due_at)
})

const remainingAttempts = computed(() => {
  return Math.max(0, maxAttempts.value - submissions.value.length)
})

const formatFileSize = (bytes: number) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(2) + ' MB'
}

const formatDueDate = (dueDate: string) => {
  const now = new Date()
  const due = new Date(dueDate)
  const diff = due.getTime() - now.getTime()
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60))
  
  if (diff < 0) return '已截止'
  if (days > 0) return `剩余 ${days} 天 ${hours} 小时`
  if (hours > 0) return `剩余 ${hours} 小时`
  return '即将截止'
}

const getStatusType = (status: string) => {
  const statusMap: Record<string, any> = {
    draft: 'info',
    submitted: 'warning',
    grading: 'warning',
    graded: 'success'
  }
  return statusMap[status] || 'info'
}

const getStatusText = (status: string) => {
  const textMap: Record<string, string> = {
    draft: '草稿',
    submitted: '已提交',
    grading: '批改中',
    graded: '已批改'
  }
  return textMap[status] || status
}

const canDeleteSubmission = (submission: Submission) => {
  return !submission.grade && remainingAttempts.value > 0
}

const handleFileChange = (file: UploadFile) => {
  // Validate file type
  if (assignment.value) {
    const allowedTypes = assignment.value.allowed_types.split(',').map(t => t.trim())
    const fileExt = '.' + (file.name.split('.').pop() || '')
    if (!allowedTypes.includes(fileExt)) {
      ElMessage.error(`不支持的文件类型: ${fileExt}`)
      fileList.value = fileList.value.filter(f => f.uid !== file.uid)
      return
    }
    
    // Validate file size
    if (file.size && file.size > assignment.value.allowed_size_bytes) {
      ElMessage.error(`文件 ${file.name} 超过大小限制`)
      fileList.value = fileList.value.filter(f => f.uid !== file.uid)
      return
    }
  }
}

const handleFileRemove = (file: UploadFile) => {
  fileList.value = fileList.value.filter(f => f.uid !== file.uid)
}

const handleReset = () => {
  fileList.value = []
  submitForm.value.comment = ''
  uploadRef.value?.clearFiles()
}

const handleSubmit = async () => {
  if (fileList.value.length === 0) {
    ElMessage.warning('请选择要提交的文件')
    return
  }

  try {
    uploading.value = true
    const formData = new FormData()
    
    fileList.value.forEach(file => {
      if (file.raw) {
        formData.append('files', file.raw)
      }
    })
    
    if (submitForm.value.comment) {
      formData.append('comment', submitForm.value.comment)
    }

    await http.post(`/submissions/assignments/${assignmentId.value}`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    ElMessage.success('作业提交成功！')
    handleReset()
    await loadSubmissions()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '提交失败')
  } finally {
    uploading.value = false
  }
}

const handleDeleteSubmission = async (submissionId: number) => {
  try {
    await ElMessageBox.confirm('确定要删除这次提交吗？删除后可以重新提交。', '确认删除', {
      type: 'warning'
    })
    
    await http.delete(`/submissions/${submissionId}`)
    ElMessage.success('删除成功')
    await loadSubmissions()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }
}

const downloadFile = async (submissionId: number, fileId: number) => {
  try {
    const response = await http.get(
      `/submissions/${submissionId}/files/${fileId}/download`,
      { responseType: 'blob' }
    )
    
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', '')
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  } catch (error) {
    ElMessage.error('下载失败')
  }
}

const loadAssignment = async () => {
  try {
    loading.value = true
    const { data } = await http.get<Assignment>(`/assignments/${assignmentId.value}`)
    assignment.value = data
    maxAttempts.value = (data as any).max_attempts || 3
  } catch (error) {
    ElMessage.error('加载作业信息失败')
    router.back()
  } finally {
    loading.value = false
  }
}

const loadSubmissions = async () => {
  try {
    const { data } = await http.get<Submission[]>(
      `/submissions/assignments/${assignmentId.value}/me`
    )
    submissions.value = data
  } catch (error) {
    console.error('Failed to load submissions:', error)
  }
}

onMounted(async () => {
  await loadAssignment()
  await loadSubmissions()
})
</script>

<style scoped>
.assignment-submit-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.el-page-header {
  margin-bottom: 20px;
}

.el-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h2 {
  margin: 0;
}

.assignment-info {
  margin-top: 20px;
}

.description {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.description h3 {
  margin-bottom: 10px;
}

.markdown-content {
  line-height: 1.8;
}

.markdown-content :deep(pre) {
  background: #f5f5f5;
  padding: 15px;
  border-radius: 4px;
  overflow-x: auto;
}

.markdown-content :deep(code) {
  background: #f5f5f5;
  padding: 2px 6px;
  border-radius: 3px;
}

.submission-item {
  padding: 10px 0;
}

.submission-header {
  display: flex;
  gap: 10px;
  margin-bottom: 10px;
}

.submission-comment,
.submission-files,
.submission-feedback {
  margin-top: 10px;
}

.file-tag {
  margin-right: 10px;
  margin-bottom: 5px;
  cursor: pointer;
}

.file-tag:hover {
  opacity: 0.8;
}

.submission-actions {
  margin-top: 10px;
}

.el-icon--upload {
  font-size: 67px;
  color: #8c939d;
  margin: 40px 0 16px;
  line-height: 50px;
}

.el-upload__text {
  color: #606266;
  font-size: 14px;
  text-align: center;
}

.el-upload__text em {
  color: #409eff;
  font-style: normal;
}

@media (max-width: 768px) {
  .assignment-submit-page {
    padding: 10px;
  }
  
  .card-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
}
</style>
