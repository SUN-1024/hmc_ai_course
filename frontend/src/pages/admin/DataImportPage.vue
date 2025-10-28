<template>
  <div class="data-import-page">
    <div class="page-header">
      <h1>数据导入管理</h1>
      <p class="page-description">批量导入学生、教师和班级信息</p>
    </div>

    <div class="import-sections">
      <!-- 学生导入 -->
      <el-card class="import-section" shadow="hover">
        <template #header>
          <div class="card-header">
            <span class="section-title">学生信息导入</span>
            <el-button type="primary" size="small" @click="downloadTemplate('students')">
              下载模板
            </el-button>
          </div>
        </template>

        <div class="import-content">
          <p class="import-description">
            导入学生信息，支持批量创建学生账户并分配到班级
          </p>

          <el-upload
            class="upload-demo"
            drag
            :action="uploadUrl('students')"
            :headers="uploadHeaders"
            :on-success="handleStudentImportSuccess"
            :on-error="handleImportError"
            :before-upload="beforeUpload"
            accept=".csv"
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">
              拖拽CSV文件到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                只能上传CSV文件，且不超过10MB
              </div>
            </template>
          </el-upload>

          <!-- 导入结果 -->
          <div v-if="studentImportResult" class="import-result">
            <el-alert
              :title="`成功导入 ${studentImportResult.imported_count} 名学生`"
              :type="studentImportResult.errors.length > 0 ? 'warning' : 'success'"
              :closable="false"
            >
              <div v-if="studentImportResult.errors.length > 0">
                <p><strong>导入错误：</strong></p>
                <ul>
                  <li v-for="error in studentImportResult.errors" :key="error">
                    {{ error }}
                  </li>
                </ul>
              </div>
            </el-alert>
          </div>
        </div>
      </el-card>

      <!-- 教师导入 -->
      <el-card class="import-section" shadow="hover">
        <template #header>
          <div class="card-header">
            <span class="section-title">教师信息导入</span>
            <el-button type="primary" size="small" @click="downloadTemplate('teachers')">
              下载模板
            </el-button>
          </div>
        </template>

        <div class="import-content">
          <p class="import-description">
            导入教师信息，支持设置教师角色和班级分配
          </p>

          <el-upload
            class="upload-demo"
            drag
            :action="uploadUrl('teachers')"
            :headers="uploadHeaders"
            :on-success="handleTeacherImportSuccess"
            :on-error="handleImportError"
            :before-upload="beforeUpload"
            accept=".csv"
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">
              拖拽CSV文件到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                只能上传CSV文件，且不超过10MB
              </div>
            </template>
          </el-upload>

          <!-- 导入结果 -->
          <div v-if="teacherImportResult" class="import-result">
            <el-alert
              :title="`成功导入 ${teacherImportResult.imported_count} 名教师`"
              :type="teacherImportResult.errors.length > 0 ? 'warning' : 'success'"
              :closable="false"
            >
              <div v-if="teacherImportResult.errors.length > 0">
                <p><strong>导入错误：</strong></p>
                <ul>
                  <li v-for="error in teacherImportResult.errors" :key="error">
                    {{ error }}
                  </li>
                </ul>
              </div>
            </el-alert>
          </div>
        </div>
      </el-card>

      <!-- 班级导入 -->
      <el-card class="import-section" shadow="hover">
        <template #header>
          <div class="card-header">
            <span class="section-title">班级信息导入</span>
            <el-button type="primary" size="small" @click="downloadTemplate('classrooms')">
              下载模板
            </el-button>
          </div>
        </template>

        <div class="import-content">
          <p class="import-description">
            导入班级信息，创建新的教学班级
          </p>

          <el-upload
            class="upload-demo"
            drag
            :action="uploadUrl('classrooms')"
            :headers="uploadHeaders"
            :on-success="handleClassroomImportSuccess"
            :on-error="handleImportError"
            :before-upload="beforeUpload"
            accept=".csv"
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">
              拖拽CSV文件到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                只能上传CSV文件，且不超过10MB
              </div>
            </template>
          </el-upload>

          <!-- 导入结果 -->
          <div v-if="classroomImportResult" class="import-result">
            <el-alert
              :title="`成功导入 ${classroomImportResult.imported_count} 个班级`"
              :type="classroomImportResult.errors.length > 0 ? 'warning' : 'success'"
              :closable="false"
            >
              <div v-if="classroomImportResult.errors.length > 0">
                <p><strong>导入错误：</strong></p>
                <ul>
                  <li v-for="error in classroomImportResult.errors" :key="error">
                    {{ error }}
                  </li>
                </ul>
              </div>
            </el-alert>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 数据导出 -->
    <div class="export-section">
      <el-card shadow="hover">
        <template #header>
          <span class="section-title">数据导出</span>
        </template>

        <div class="export-actions">
          <el-button type="primary" @click="exportData('users')">
            导出用户数据
          </el-button>
          <el-button type="primary" @click="exportData('classrooms')">
            导出班级数据
          </el-button>
          <el-button type="primary" @click="exportData('submissions')">
            导出提交数据
          </el-button>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

// 响应式数据
const studentImportResult = ref<any>(null)
const teacherImportResult = ref<any>(null)
const classroomImportResult = ref<any>(null)

// 计算属性
const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${authStore.token}`
}))

const uploadUrl = (type: string) => {
  const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
  if (type === 'students' || type === 'teachers') {
    return `${baseUrl}/api/v1/import-export/users/csv`
  } else if (type === 'classrooms') {
    return `${baseUrl}/api/v1/import-export/classrooms/csv`
  }
  return ''
}

// 方法
const beforeUpload = (file: File) => {
  const isCSV = file.type === 'text/csv' || file.name.endsWith('.csv')
  const isLt10M = file.size / 1024 / 1024 < 10

  if (!isCSV) {
    ElMessage.error('只能上传CSV文件!')
    return false
  }
  if (!isLt10M) {
    ElMessage.error('文件大小不能超过10MB!')
    return false
  }
  return true
}

const handleStudentImportSuccess = (response: any) => {
  studentImportResult.value = response
  ElMessage.success(`成功导入 ${response.imported_count} 名学生`)
  if (response.errors.length > 0) {
    ElMessage.warning(`有 ${response.errors.length} 个导入错误`)
  }
}

const handleTeacherImportSuccess = (response: any) => {
  teacherImportResult.value = response
  ElMessage.success(`成功导入 ${response.imported_count} 名教师`)
  if (response.errors.length > 0) {
    ElMessage.warning(`有 ${response.errors.length} 个导入错误`)
  }
}

const handleClassroomImportSuccess = (response: any) => {
  classroomImportResult.value = response
  ElMessage.success(`成功导入 ${response.imported_count} 个班级`)
  if (response.errors.length > 0) {
    ElMessage.warning(`有 ${response.errors.length} 个导入错误`)
  }
}

const handleImportError = (error: any) => {
  console.error('Import error:', error)
  ElMessage.error('导入失败，请检查文件格式和网络连接')
}

const downloadTemplate = (type: string) => {
  const templates = {
    students: `username,password,full_name,email,role,classroom_ids
student01,password123,张三,student01@hmc.edu.cn,student,1
student02,password123,李四,student02@hmc.edu.cn,student,1,2
student03,password123,王五,student03@hmc.edu.cn,student,2`,
    teachers: `username,password,full_name,email,role,classroom_ids
teacher01,password123,孙老师,sun.teacher@hmc.edu.cn,teacher,1,2
teacher02,password123,李老师,li.teacher@hmc.edu.cn,teacher,3,4
ta01,password123,王助教,wang.ta@hmc.edu.cn,ta,1`,
    classrooms: `name,code
临床2501,LC2501
康复2502,KF2502
影像2503,YX2503
检验2504,JY2504
护理2505,HL2505`
  }

  const content = templates[type as keyof typeof templates]
  const blob = new Blob([content], { type: 'text/csv;charset=utf-8;' })
  const link = document.createElement('a')
  const url = URL.createObjectURL(blob)

  link.setAttribute('href', url)
  link.setAttribute('download', `${type}_template.csv`)
  link.style.visibility = 'hidden'

  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

const exportData = (type: string) => {
  const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
  let url = ''

  switch (type) {
    case 'users':
      url = `${baseUrl}/api/v1/import-export/users/csv`
      break
    case 'classrooms':
      url = `${baseUrl}/api/v1/import-export/classrooms/csv`
      break
    case 'submissions':
      url = `${baseUrl}/api/v1/import-export/submissions/csv`
      break
  }

  if (url) {
    // 创建隐藏的链接进行下载
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `${type}_export.csv`)
    link.setAttribute('target', '_blank')
    link.style.display = 'none'

    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)

    ElMessage.success('导出请求已发送，文件将自动下载')
  }
}
</script>

<style scoped>
.data-import-page {
  padding: 24px;
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 32px;
}

.page-header h1 {
  font-size: 2.5rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 8px;
}

.page-description {
  font-size: 1.1rem;
  color: #7f8c8d;
}

.import-sections {
  display: flex;
  flex-direction: column;
  gap: 24px;
  margin-bottom: 32px;
}

.import-section {
  border-radius: 8px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.section-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #2c3e50;
}

.import-content {
  padding: 16px 0;
}

.import-description {
  color: #7f8c8d;
  margin-bottom: 16px;
}

.upload-demo {
  width: 100%;
}

.import-result {
  margin-top: 16px;
}

.export-section {
  margin-top: 32px;
}

.export-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

@media (max-width: 768px) {
  .data-import-page {
    padding: 16px;
  }

  .page-header h1 {
    font-size: 2rem;
  }

  .export-actions {
    flex-direction: column;
  }

  .export-actions .el-button {
    width: 100%;
  }
}
</style>