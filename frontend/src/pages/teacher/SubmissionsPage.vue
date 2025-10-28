<template>
  <div class="submissions-page">
    <el-page-header @back="$router.back()" content="学生提交管理" />

    <!-- Filters -->
    <el-card class="filters-section" shadow="hover">
      <el-form :model="filterForm" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="选择作业">
              <el-select
                v-model="filterForm.assignmentId"
                placeholder="请选择作业"
                clearable
                @change="handleFilterChange"
              >
                <el-option
                  v-for="assignment in assignments"
                  :key="assignment.id"
                  :label="assignment.title"
                  :value="assignment.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="选择班级">
              <el-select
                v-model="filterForm.classroomId"
                placeholder="请选择班级"
                clearable
                @change="handleFilterChange"
              >
                <el-option
                  v-for="classroom in classrooms"
                  :key="classroom.id"
                  :label="classroom.name"
                  :value="classroom.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="提交状态">
              <el-select
                v-model="filterForm.status"
                placeholder="请选择状态"
                clearable
                @change="handleFilterChange"
              >
                <el-option label="已提交" value="submitted" />
                <el-option label="批改中" value="grading" />
                <el-option label="已批改" value="graded" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
    </el-card>

    <!-- Actions -->
    <el-card class="actions-section" shadow="hover">
      <div class="actions-container">
        <el-button
          type="primary"
          :loading="downloading"
          :disabled="filteredSubmissions.length === 0"
          @click="handleBatchDownload"
        >
          <el-icon><Download /></el-icon>
          批量下载 ({{ filteredSubmissions.length }})
        </el-button>
        <el-button @click="handleRefresh">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </el-card>

    <!-- Submissions Table -->
    <el-card class="table-section" shadow="hover">
      <template #header>
        <div class="table-header">
          <h3>学生提交列表</h3>
          <div class="table-stats">
            共 {{ filteredSubmissions.length }} 个提交
          </div>
        </div>
      </template>

      <el-table
        v-loading="loading"
        :data="filteredSubmissions"
        style="width: 100%"
        stripe
      >
        <el-table-column prop="student.name" label="学生姓名" width="120" />
        <el-table-column prop="student.student_id" label="学号" width="120" />
        <el-table-column label="班级" width="150">
          <template #default="{ row }">
            <el-tag
              v-for="classroom in row.student.classrooms"
              :key="classroom.id"
              class="classroom-tag"
            >
              {{ classroom.name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="assignment.title" label="作业" width="200" />
        <el-table-column prop="version" label="版本" width="80" align="center">
          <template #default="{ row }">
            <el-tag>v{{ row.version }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="submitted_at" label="提交时间" width="180">
          <template #default="{ row }">
            {{ new Date(row.submitted_at).toLocaleString('zh-CN') }}
          </template>
        </el-table-column>
        <el-table-column label="得分" width="100" align="center">
          <template #default="{ row }">
            <span v-if="row.grade" class="score">
              {{ row.grade.score }}
            </span>
            <span v-else class="no-score">-</span>
          </template>
        </el-table-column>
        <el-table-column label="提交文件" min-width="200">
          <template #default="{ row }">
            <div class="files-container">
              <el-tag
                v-for="file in row.files"
                :key="file.id"
                class="file-tag"
                @click="downloadFile(row.id, file.id)"
              >
                <el-icon><Document /></el-icon>
                {{ file.file_name }} ({{ formatFileSize(file.size_bytes) }})
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button
              type="primary"
              size="small"
              @click="handleGrade(row)"
            >
              批改
            </el-button>
            <el-button
              type="info"
              size="small"
              @click="handleViewDetails(row)"
            >
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- Grade Dialog -->
    <el-dialog
      v-model="gradeDialogVisible"
      title="批改作业"
      width="600px"
      :before-close="handleGradeDialogClose"
    >
      <el-form
        v-if="currentSubmission"
        :model="gradeForm"
        :rules="gradeRules"
        label-width="80px"
      >
        <el-form-item label="学生">
          <div>{{ currentSubmission.student.name }} ({{ currentSubmission.student.student_id }})</div>
        </el-form-item>
        <el-form-item label="作业">
          <div>{{ currentSubmission.assignment.title }}</div>
        </el-form-item>
        <el-form-item label="得分" prop="score">
          <el-input-number
            v-model="gradeForm.score"
            :min="0"
            :max="currentSubmission.assignment.max_score"
            placeholder="请输入得分"
          />
          <span class="max-score">/ {{ currentSubmission.assignment.max_score }}</span>
        </el-form-item>
        <el-form-item label="反馈" prop="feedback">
          <el-input
            v-model="gradeForm.feedback"
            type="textarea"
            :rows="4"
            placeholder="请输入批改反馈"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="handleGradeDialogClose">取消</el-button>
        <el-button type="primary" :loading="grading" @click="handleGradeSubmit">
          提交批改
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox, type FormRules } from 'element-plus'
import { Download, Refresh, Document } from '@element-plus/icons-vue'
import http from '@/api/http'
import type { Assignment, Submission, Classroom } from '@/types'

const router = useRouter()

const loading = ref(false)
const downloading = ref(false)
const grading = ref(false)
const gradeDialogVisible = ref(false)

const assignments = ref<Assignment[]>([])
const classrooms = ref<Classroom[]>([])
const submissions = ref<Submission[]>([])
const currentSubmission = ref<Submission | null>(null)

const filterForm = ref({
  assignmentId: null as number | null,
  classroomId: null as number | null,
  status: '' as string
})

const gradeForm = ref({
  score: 0,
  feedback: ''
})

const gradeRules: FormRules = {
  score: [
    { required: true, message: '请输入得分', trigger: 'blur' }
  ]
}

const filteredSubmissions = computed(() => {
  let filtered = submissions.value

  if (filterForm.value.assignmentId) {
    filtered = filtered.filter(s => s.assignment_id === filterForm.value.assignmentId)
  }

  if (filterForm.value.classroomId) {
    filtered = filtered.filter(s =>
      s.student.classrooms.some(c => c.id === filterForm.value.classroomId)
    )
  }

  if (filterForm.value.status) {
    filtered = filtered.filter(s => s.status === filterForm.value.status)
  }

  return filtered
})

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

const formatFileSize = (bytes: number) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(2) + ' MB'
}

const handleFilterChange = () => {
  // Filtering is handled by computed property
}

const handleRefresh = async () => {
  await loadData()
  ElMessage.success('数据已刷新')
}

const handleBatchDownload = async () => {
  if (filteredSubmissions.value.length === 0) {
    ElMessage.warning('没有可下载的提交')
    return
  }

  try {
    downloading.value = true

    const assignmentId = filterForm.value.assignmentId
    const classroomId = filterForm.value.classroomId

    let url = `/submissions/assignments/${assignmentId}/batch-download`
    if (classroomId) {
      url += `?classroom_id=${classroomId}`
    }

    const response = await http.get(url, { responseType: 'blob' })

    const urlObject = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = urlObject
    link.setAttribute('download', `submissions-${new Date().getTime()}.zip`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)

    ElMessage.success('批量下载成功')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '下载失败')
  } finally {
    downloading.value = false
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

const handleGrade = (submission: Submission) => {
  currentSubmission.value = submission
  gradeForm.value = {
    score: submission.grade?.score || 0,
    feedback: submission.grade?.feedback_md || ''
  }
  gradeDialogVisible.value = true
}

const handleViewDetails = (submission: Submission) => {
  // Navigate to submission details page
  router.push(`/submissions/${submission.id}`)
}

const handleGradeDialogClose = () => {
  gradeDialogVisible.value = false
  currentSubmission.value = null
  gradeForm.value = { score: 0, feedback: '' }
}

const handleGradeSubmit = async () => {
  if (!currentSubmission.value) return

  try {
    grading.value = true

    await http.post(`/grades/submissions/${currentSubmission.value.id}`, {
      score: gradeForm.value.score,
      feedback_md: gradeForm.value.feedback
    })

    ElMessage.success('批改成功')
    handleGradeDialogClose()
    await loadSubmissions()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '批改失败')
  } finally {
    grading.value = false
  }
}

const loadAssignments = async () => {
  try {
    const { data } = await http.get<Assignment[]>('/assignments')
    assignments.value = data
  } catch (error) {
    console.error('Failed to load assignments:', error)
  }
}

const loadClassrooms = async () => {
  try {
    const { data } = await http.get<Classroom[]>('/classrooms')
    classrooms.value = data
  } catch (error) {
    console.error('Failed to load classrooms:', error)
  }
}

const loadSubmissions = async () => {
  try {
    loading.value = true

    // Load all submissions for teacher's courses
    const { data } = await http.get<Submission[]>('/submissions')
    submissions.value = data
  } catch (error) {
    console.error('Failed to load submissions:', error)
    ElMessage.error('加载提交数据失败')
  } finally {
    loading.value = false
  }
}

const loadData = async () => {
  await Promise.all([
    loadAssignments(),
    loadClassrooms(),
    loadSubmissions()
  ])
}

onMounted(async () => {
  await loadData()
})
</script>

<style scoped>
.submissions-page {
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
}

.el-page-header {
  margin-bottom: 20px;
}

.el-card {
  margin-bottom: 20px;
}

.filters-section {
  background: #f8f9fa;
}

.actions-section {
  background: #f0f7ff;
}

.actions-container {
  display: flex;
  gap: 10px;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.table-header h3 {
  margin: 0;
}

.table-stats {
  color: #666;
  font-size: 14px;
}

.classroom-tag {
  margin-right: 5px;
  margin-bottom: 5px;
}

.files-container {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

.file-tag {
  cursor: pointer;
}

.file-tag:hover {
  opacity: 0.8;
}

.score {
  font-weight: bold;
  color: #67c23a;
}

.no-score {
  color: #909399;
}

.max-score {
  margin-left: 10px;
  color: #666;
}

@media (max-width: 768px) {
  .submissions-page {
    padding: 10px;
  }

  .table-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }

  .actions-container {
    flex-direction: column;
  }
}
</style>