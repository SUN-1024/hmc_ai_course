<template>
  <div class="admin-courses-page">
    <div class="page-header">
      <h1>课程内容管理</h1>
      <p class="page-description">管理系统课程内容和教学大纲</p>
    </div>

    <!-- Course Overview -->
    <div class="content-section">
      <div class="section-header">
        <h2>课程概览</h2>
        <el-button type="primary" @click="createNewCourse">
          <el-icon><Plus /></el-icon>
          创建新课程
        </el-button>
      </div>

      <div class="courses-grid">
        <div class="course-card" v-for="course in courses" :key="course.id">
          <div class="course-header">
            <h3 class="course-title">{{ course.title }}</h3>
            <div class="course-status">
              <el-tag :type="getStatusType(course.status)">{{ course.status }}</el-tag>
            </div>
          </div>
          <div class="course-info">
            <div class="info-item">
              <span class="label">课程代码:</span>
              <span class="value">{{ course.code }}</span>
            </div>
            <div class="info-item">
              <span class="label">学期:</span>
              <span class="value">{{ course.semester }}</span>
            </div>
            <div class="info-item">
              <span class="label">周数:</span>
              <span class="value">{{ course.totalWeeks }} 周</span>
            </div>
          </div>
          <div class="course-actions">
            <el-button size="small" @click="editCourse(course)">编辑课程</el-button>
            <el-button size="small" type="primary" @click="manageSyllabus(course)">
              管理大纲
            </el-button>
            <el-button size="small" type="success" @click="manageAssignments(course)">
              作业管理
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- Quick Actions -->
    <div class="content-section">
      <h2>快速操作</h2>
      <div class="quick-actions">
        <el-card class="action-card" @click="manageSyllabus()">
          <div class="action-content">
            <el-icon class="action-icon"><Document /></el-icon>
            <h3>编辑教学大纲</h3>
            <p>修改16周课程内容和学习目标</p>
          </div>
        </el-card>
        <el-card class="action-card" @click="manageAssignments()">
          <div class="action-content">
            <el-icon class="action-icon"><Edit /></el-icon>
            <h3>管理作业</h3>
            <p>创建和编辑课程作业</p>
          </div>
        </el-card>
        <el-card class="action-card" @click="manageMaterials()">
          <div class="action-content">
            <el-icon class="action-icon"><Folder /></el-icon>
            <h3>课程资料</h3>
            <p>上传和管理课程资料</p>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, Document, Edit, Folder } from '@element-plus/icons-vue'

const router = useRouter()

// Mock data - in real implementation, fetch from API
const courses = ref([
  {
    id: 1,
    title: '医学人工智能实践',
    code: 'CS231N-MAI',
    semester: '2025春季学期',
    totalWeeks: 16,
    status: 'active'
  }
])

const getStatusType = (status: string) => {
  const statusMap: Record<string, string> = {
    active: 'success',
    draft: 'info',
    archived: 'warning',
    inactive: 'danger'
  }
  return statusMap[status] || 'info'
}

const createNewCourse = () => {
  ElMessage.info('创建新课程功能开发中')
}

const editCourse = (course: any) => {
  ElMessage.info(`编辑课程: ${course.title}`)
}

const manageSyllabus = (course?: any) => {
  router.push('/admin/syllabus')
}

const manageAssignments = (course?: any) => {
  router.push('/admin/assignments')
}

const manageMaterials = () => {
  ElMessage.info('课程资料管理功能开发中')
}

onMounted(() => {
  // Fetch courses from API
  console.log('AdminCoursesPage mounted')
})
</script>

<style scoped>
.admin-courses-page {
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

.content-section {
  margin-bottom: 40px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.section-header h2 {
  font-size: 1.8rem;
  color: #2c3e50;
  margin: 0;
}

.courses-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.course-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  border: 1px solid #e1e8ed;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.course-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.course-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.course-title {
  font-size: 1.3rem;
  font-weight: 600;
  color: #2c3e50;
  margin: 0;
  flex: 1;
}

.course-info {
  margin-bottom: 20px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 0.9rem;
}

.info-item .label {
  color: #7f8c8d;
  font-weight: 500;
}

.info-item .value {
  color: #2c3e50;
  font-weight: 600;
}

.course-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.quick-actions {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}

.action-card {
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  border: 1px solid #e1e8ed;
}

.action-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.action-content {
  text-align: center;
  padding: 20px;
}

.action-icon {
  font-size: 2.5rem;
  color: #3498db;
  margin-bottom: 16px;
}

.action-content h3 {
  font-size: 1.2rem;
  color: #2c3e50;
  margin-bottom: 8px;
}

.action-content p {
  color: #7f8c8d;
  font-size: 0.9rem;
  line-height: 1.4;
}

@media (max-width: 768px) {
  .admin-courses-page {
    padding: 16px;
  }

  .courses-grid {
    grid-template-columns: 1fr;
  }

  .quick-actions {
    grid-template-columns: 1fr;
  }

  .course-actions {
    flex-direction: column;
  }

  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }
}
</style>