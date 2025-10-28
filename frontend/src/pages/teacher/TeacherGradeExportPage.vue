<template>
  <div class="page" v-loading="loading">
    <div class="page-header">
      <h2>成绩导出</h2>
    </div>

    <div class="card">
      <h3>选择班级导出成绩</h3>
      <div class="form-section">
        <el-select v-model="selectedClassroomId" placeholder="请选择班级" @change="onClassroomChange">
          <el-option
            v-for="classroom in classrooms"
            :key="classroom.id"
            :label="`${classroom.name} (${classroom.code})`"
            :value="classroom.id"
          />
        </el-select>

        <el-button
          v-if="selectedClassroomId"
          type="primary"
          @click="exportGrades"
          :loading="exporting"
        >
          <el-icon><Download /></el-icon>
          导出成绩 CSV
        </el-button>
      </div>
    </div>

    <!-- Grade Statistics Preview -->
    <div v-if="selectedClassroomId && !showStats" class="card">
      <el-button type="info" @click="loadStats">加载成绩统计</el-button>
    </div>

    <div v-if="gradeStats" class="card">
      <h3>{{ gradeStats.classroom_name }} ({{ gradeStats.classroom_code }})</h3>

      <div class="stats-grid">
        <div class="stat-item">
          <div class="stat-label">学生人数</div>
          <div class="stat-value">{{ gradeStats.student_count }}</div>
        </div>
        <div class="stat-item">
          <div class="stat-label">已评分作业数</div>
          <div class="stat-value">{{ gradeStats.graded_submission_count }}</div>
        </div>
        <div class="stat-item">
          <div class="stat-label">平均分</div>
          <div class="stat-value">{{ gradeStats.average_score ?? '-' }}</div>
        </div>
        <div class="stat-item">
          <div class="stat-label">最高分</div>
          <div class="stat-value">{{ gradeStats.max_score ?? '-' }}</div>
        </div>
        <div class="stat-item">
          <div class="stat-label">最低分</div>
          <div class="stat-value">{{ gradeStats.min_score ?? '-' }}</div>
        </div>
      </div>

      <!-- Student Grades Table -->
      <h4 style="margin-top: 24px">学生成绩详情</h4>
      <el-table :data="gradeStats.students" border stripe size="small" max-height="400">
        <el-table-column prop="student_id" label="学号" width="100" />
        <el-table-column prop="full_name" label="姓名" />
        <el-table-column prop="average_score" label="平均分" width="100" />
        <el-table-column prop="submission_count" label="提交次数" width="100" />
        <el-table-column label="各作业成绩">
          <template #default="{ row }">
            <div class="grades-detail">
              <span v-for="(grade, idx) in row.grades" :key="idx" class="grade-badge">
                {{ grade.assignment_title }}: {{ grade.score ?? '-' }}
              </span>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Download } from '@element-plus/icons-vue'
import http from '@/api/http'
import type { Classroom } from '@/types'

interface StudentGrade {
  student_id: string | null
  full_name: string | null
  average_score: number | null
  submission_count: number
  grades: Array<{
    assignment_id: number
    assignment_title: string
    score: number | null
    graded_at: string
  }>
}

interface ClassroomGradeStats {
  classroom_id: number
  classroom_name: string
  classroom_code: string
  student_count: number
  graded_submission_count: number
  average_score: number | null
  max_score: number | null
  min_score: number | null
  students: StudentGrade[]
}

const loading = ref(false)
const exporting = ref(false)
const showStats = ref(false)
const classrooms = ref<Classroom[]>([])
const selectedClassroomId = ref<number | null>(null)
const gradeStats = ref<ClassroomGradeStats | null>(null)

async function fetchClassrooms() {
  loading.value = true
  try {
    const { data } = await http.get<Classroom[]>('/classrooms')
    // Filter to only classrooms where user is a teacher
    classrooms.value = data
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '获取班级列表失败')
  } finally {
    loading.value = false
  }
}

async function loadStats() {
  if (!selectedClassroomId.value) {
    ElMessage.warning('请先选择班级')
    return
  }

  loading.value = true
  try {
    const { data } = await http.get<ClassroomGradeStats>(
      `/grades/classrooms/${selectedClassroomId.value}/stats`
    )
    gradeStats.value = data
    showStats.value = true
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '加载成绩统计失败')
  } finally {
    loading.value = false
  }
}

async function exportGrades() {
  if (!selectedClassroomId.value) {
    ElMessage.warning('请先选择班级')
    return
  }

  exporting.value = true
  try {
    const response = await http.get(
      `/grades/classrooms/${selectedClassroomId.value}/export`,
      {
        responseType: 'blob'
      }
    )

    // Create download link
    const url = window.URL.createObjectURL(response.data)
    const link = document.createElement('a')
    link.href = url

    // Extract filename from content-disposition header
    const contentDisposition = response.headers['content-disposition']
    let filename = 'grades_export.csv'
    if (contentDisposition) {
      const filenameMatch = contentDisposition.match(/filename=(.+?)(?:;|$)/)
      if (filenameMatch && filenameMatch[1]) {
        filename = filenameMatch[1].replace(/"/g, '')
      }
    }

    link.download = filename
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)

    ElMessage.success('成绩导出成功')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '导出成绩失败')
  } finally {
    exporting.value = false
  }
}

function onClassroomChange() {
  gradeStats.value = null
  showStats.value = false
}

onMounted(() => {
  fetchClassrooms()
})
</script>

<style scoped>
.page {
  background: #fff;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 12px 24px rgba(31, 45, 61, 0.08);
}

.page-header {
  margin-bottom: 24px;
}

.page-header h2 {
  margin: 0;
  font-size: 24px;
  font-weight: 500;
}

.card {
  margin-bottom: 24px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.card h3 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 500;
}

.card h4 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 500;
}

.form-section {
  display: flex;
  gap: 12px;
  align-items: center;
}

.form-section :deep(.el-select) {
  width: 300px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.stat-item {
  padding: 16px;
  background: #fff;
  border-radius: 8px;
  border: 1px solid #dcdfe6;
}

.stat-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}

.grades-detail {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.grade-badge {
  padding: 4px 8px;
  background: #e8f4f8;
  border-radius: 4px;
  font-size: 12px;
  color: #0ea5e9;
}
</style>
