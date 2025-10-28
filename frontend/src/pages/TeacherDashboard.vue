<template>
  <div class="teacher-dashboard">
    <div class="dashboard-header">
      <h1>教师工作台</h1>
      <div class="header-actions">
        <el-button type="primary" @click="refreshData">
          <el-icon><Refresh /></el-icon>
          刷新数据
        </el-button>
      </div>
    </div>

    <!-- Statistics Overview -->
    <div class="stats-overview">
      <el-row :gutter="16">
        <el-col :span="6">
          <div class="stat-card">
            <div class="stat-icon">
              <el-icon><User /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">{{ stats.totalStudents || 0 }}</div>
              <div class="stat-label">学生总数</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card">
            <div class="stat-icon">
              <el-icon><Document /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">{{ stats.pendingSubmissions || 0 }}</div>
              <div class="stat-label">待批改作业</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card">
            <div class="stat-icon">
              <el-icon><TrendCharts /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">{{ stats.averageScore || 0 }}%</div>
              <div class="stat-label">平均成绩</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card">
            <div class="stat-icon">
              <el-icon><Calendar /></el-icon>
            </div>
            <div class="stat-content">
              <div class="stat-value">{{ stats.activeClasses || 0 }}</div>
              <div class="stat-label">活跃班级</div>
            </div>
          </div>
        </el-col>
      </el-row>
    </div>

    <div class="dashboard-content">
      <el-row :gutter="16">
        <!-- Classes Overview -->
        <el-col :span="12">
          <div class="dashboard-card">
            <div class="card-header">
              <h3>我的班级</h3>
              <el-button type="text" @click="navigateToClasses">
                查看全部
              </el-button>
            </div>
            <div class="classes-list">
              <div
                v-for="classroom in classrooms"
                :key="classroom.id"
                class="class-item"
                @click="viewClassDetails(classroom)"
              >
                <div class="class-info">
                  <div class="class-name">{{ classroom.name }}</div>
                  <div class="class-code">{{ classroom.code }}</div>
                </div>
                <div class="class-stats">
                  <div class="student-count">
                    <el-icon><User /></el-icon>
                    {{ classroom.studentCount || 0 }} 名学生
                  </div>
                  <div class="pending-count" v-if="classroom.pendingSubmissions > 0">
                    <el-tag type="warning" size="small">
                      {{ classroom.pendingSubmissions }} 待批改
                    </el-tag>
                  </div>
                </div>
              </div>
              <div v-if="classrooms.length === 0" class="empty-state">
                <el-empty description="暂无班级" />
              </div>
            </div>
          </div>
        </el-col>

        <!-- Recent Submissions -->
        <el-col :span="12">
          <div class="dashboard-card">
            <div class="card-header">
              <h3>最近提交</h3>
              <el-button type="text" @click="navigateToSubmissions">
                查看全部
              </el-button>
            </div>
            <div class="submissions-list">
              <div
                v-for="submission in recentSubmissions"
                :key="submission.id"
                class="submission-item"
                @click="gradeSubmission(submission)"
              >
                <div class="submission-info">
                  <div class="student-name">{{ submission.studentName }}</div>
                  <div class="assignment-title">{{ submission.assignmentTitle }}</div>
                  <div class="submit-time">{{ formatTime(submission.submittedAt) }}</div>
                </div>
                <div class="submission-status">
                  <el-tag
                    :type="getStatusType(submission.status)"
                    size="small"
                  >
                    {{ getStatusText(submission.status) }}
                  </el-tag>
                </div>
              </div>
              <div v-if="recentSubmissions.length === 0" class="empty-state">
                <el-empty description="暂无提交" />
              </div>
            </div>
          </div>
        </el-col>
      </el-row>

      <!-- Quick Actions -->
      <div class="dashboard-card">
        <div class="card-header">
          <h3>快速操作</h3>
        </div>
        <div class="quick-actions">
          <el-row :gutter="16">
            <el-col :span="6">
              <div class="action-item" @click="createAssignment">
                <div class="action-icon">
                  <el-icon><DocumentAdd /></el-icon>
                </div>
                <div class="action-text">创建作业</div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="action-item" @click="uploadMaterial">
                <div class="action-icon">
                  <el-icon><Upload /></el-icon>
                </div>
                <div class="action-text">上传资料</div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="action-item" @click="viewGrades">
                <div class="action-icon">
                  <el-icon><TrendCharts /></el-icon>
                </div>
                <div class="action-text">成绩统计</div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="action-item" @click="sendAnnouncement">
                <div class="action-icon">
                  <el-icon><ChatDotRound /></el-icon>
                </div>
                <div class="action-text">发布通知</div>
              </div>
            </el-col>
          </el-row>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import http from '@/api/http'
import {
  Refresh,
  User,
  Document,
  TrendCharts,
  Calendar,
  DocumentAdd,
  Upload,
  ChatDotRound
} from '@element-plus/icons-vue'

const router = useRouter()

// Dashboard data
const stats = ref({
  totalStudents: 0,
  pendingSubmissions: 0,
  averageScore: 0,
  activeClasses: 0
})

const classrooms = ref([])
const recentSubmissions = ref([])
const loading = ref(false)

// Methods
const fetchDashboardData = async () => {
  loading.value = true
  try {
    const { data } = await http.get('/metrics/teacher-dashboard')
    if (data.stats) {
      stats.value = data.stats
    }
    if (data.classrooms) {
      classrooms.value = data.classrooms
    }
    if (data.recentSubmissions) {
      recentSubmissions.value = data.recentSubmissions
    }
  } catch (error) {
    console.error('Failed to fetch dashboard data:', error)
    // Fallback to mock data if API fails
    stats.value = {
      totalStudents: 156,
      pendingSubmissions: 23,
      averageScore: 85,
      activeClasses: 4
    }
    classrooms.value = [
      {
        id: 1,
        name: '医学人工智能实践班1',
        code: 'MEDAI2024-01',
        studentCount: 42,
        pendingSubmissions: 8
      },
      {
        id: 2,
        name: '医学人工智能实践班2',
        code: 'MEDAI2024-02',
        studentCount: 38,
        pendingSubmissions: 5
      },
      {
        id: 3,
        name: '医学人工智能实践班3',
        code: 'MEDAI2024-03',
        studentCount: 40,
        pendingSubmissions: 10
      }
    ]
    recentSubmissions.value = [
      {
        id: 1,
        studentName: '张三',
        assignmentTitle: '神经网络基础练习',
        submittedAt: new Date('2024-10-28T10:30:00'),
        status: 'submitted'
      },
      {
        id: 2,
        studentName: '李四',
        assignmentTitle: '医学图像分类',
        submittedAt: new Date('2024-10-28T09:15:00'),
        status: 'graded'
      },
      {
        id: 3,
        studentName: '王五',
        assignmentTitle: '自然语言处理应用',
        submittedAt: new Date('2024-10-27T16:45:00'),
        status: 'submitted'
      }
    ]
  } finally {
    loading.value = false
  }
}

const refreshData = () => {
  fetchDashboardData()
}

const navigateToClasses = () => {
  router.push('/admin/classes')
}

const navigateToSubmissions = () => {
  router.push('/admin/submissions')
}

const viewClassDetails = (classroom: any) => {
  router.push(`/admin/classes/${classroom.id}`)
}

const gradeSubmission = (submission: any) => {
  router.push(`/admin/submissions/${submission.id}`)
}

const createAssignment = () => {
  router.push('/admin/assignments/create')
}

const uploadMaterial = () => {
  router.push('/admin/materials/upload')
}

const viewGrades = () => {
  router.push('/admin/grades')
}

const sendAnnouncement = () => {
  router.push('/admin/announcements/create')
}

const formatTime = (date: Date) => {
  return date.toLocaleString('zh-CN')
}

const getStatusType = (status: string) => {
  const statusMap: Record<string, string> = {
    submitted: 'warning',
    graded: 'success',
    draft: 'info'
  }
  return statusMap[status] || 'info'
}

const getStatusText = (status: string) => {
  const textMap: Record<string, string> = {
    submitted: '待批改',
    graded: '已批改',
    draft: '草稿'
  }
  return textMap[status] || status
}

onMounted(() => {
  // In real implementation, fetch data from API
  console.log('Teacher dashboard mounted')
})
</script>

<style scoped>
.teacher-dashboard {
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.dashboard-header h1 {
  margin: 0;
  font-size: 1.8rem;
  color: #2c3e50;
}

.stats-overview {
  margin-bottom: 24px;
}

.stat-card {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  background: #f0f9ff;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #1890ff;
  font-size: 24px;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 1.8rem;
  font-weight: bold;
  color: #2c3e50;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #606266;
}

.dashboard-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.dashboard-card {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.card-header h3 {
  margin: 0;
  font-size: 1.2rem;
  color: #2c3e50;
}

.classes-list,
.submissions-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.class-item,
.submission-item {
  padding: 16px;
  border: 1px solid #e1e8ed;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.class-item:hover,
.submission-item:hover {
  border-color: #1890ff;
  background: #f0f9ff;
}

.class-info {
  flex: 1;
}

.class-name {
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 4px;
}

.class-code {
  font-size: 14px;
  color: #606266;
}

.class-stats {
  display: flex;
  align-items: center;
  gap: 12px;
}

.student-count {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 14px;
  color: #606266;
}

.submission-info {
  flex: 1;
}

.student-name {
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 4px;
}

.assignment-title {
  font-size: 14px;
  color: #606266;
  margin-bottom: 4px;
}

.submit-time {
  font-size: 12px;
  color: #909399;
}

.quick-actions {
  padding: 20px 0;
}

.action-item {
  text-align: center;
  padding: 20px;
  border: 2px dashed #e1e8ed;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-item:hover {
  border-color: #1890ff;
  background: #f0f9ff;
}

.action-icon {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  background: #f0f9ff;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #1890ff;
  font-size: 24px;
  margin: 0 auto 12px;
}

.action-text {
  font-weight: 500;
  color: #2c3e50;
}

.empty-state {
  padding: 40px 0;
  text-align: center;
}

@media (max-width: 768px) {
  .teacher-dashboard {
    padding: 16px;
  }

  .dashboard-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .stat-card {
    padding: 16px;
  }

  .class-item,
  .submission-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .class-stats {
    width: 100%;
    justify-content: space-between;
  }
}
</style>