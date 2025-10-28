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
          <div class="course-logo" v-if="course.logoPath">
            <img :src="course.logoPath" :alt="course.title" />
          </div>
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
            <el-button size="small" @click="openEditDialog(course)">编辑课程</el-button>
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

    <!-- Course Edit Dialog -->
    <el-dialog
      v-model="editDialogVisible"
      title="编辑课程信息"
      width="500px"
      @close="resetEditForm"
    >
      <el-form
        :model="editForm"
        :rules="editFormRules"
        ref="editFormRef"
        label-width="120px"
      >
        <el-form-item label="课程名称" prop="name">
          <el-input
            v-model="editForm.name"
            placeholder="输入课程名称"
          />
        </el-form-item>

        <el-form-item label="学期" prop="term">
          <el-input
            v-model="editForm.term"
            placeholder="例如: 2025-Spring"
          />
        </el-form-item>

        <el-form-item label="课程描述" prop="description">
          <el-input
            v-model="editForm.description"
            type="textarea"
            placeholder="输入课程描述"
            rows="4"
          />
        </el-form-item>

        <el-form-item label="课程Logo">
          <el-upload
            drag
            action="#"
            :auto-upload="false"
            :on-change="handleLogoChange"
            accept="image/*"
            list-type="picture"
          >
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">
              拖动图片到此或 <em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                只支持jpg、png、gif等图片格式，大小不超过5MB
              </div>
            </template>
          </el-upload>
          <div v-if="editForm.logoFile" class="logo-preview">
            <img
              :src="logoPreviewUrl"
              alt="Logo预览"
              style="max-height: 100px; margin-top: 10px"
            />
          </div>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveCourseEdit">保存</el-button>
      </template>
    </el-dialog>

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
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, Document, Edit, Folder, UploadFilled } from '@element-plus/icons-vue'
import type { FormInstance, UploadFile } from 'element-plus'

const router = useRouter()
const editFormRef = ref<FormInstance>()

// Edit dialog state
const editDialogVisible = ref(false)
const currentEditingCourse = ref<any>(null)
const editForm = ref({
  name: '',
  term: '',
  description: '',
  logoFile: null as File | null
})

const logoPreviewUrl = computed(() => {
  if (editForm.value.logoFile) {
    return URL.createObjectURL(editForm.value.logoFile)
  }
  return ''
})

// Form validation rules
const editFormRules = {
  name: [
    { required: true, message: '请输入课程名称', trigger: 'blur' },
    { min: 2, max: 128, message: '课程名称长度在2-128个字符', trigger: 'blur' }
  ],
  term: [
    { required: true, message: '请输入学期信息', trigger: 'blur' }
  ]
}

// Mock data - in real implementation, fetch from API
const courses = ref([
  {
    id: 1,
    title: '医学人工智能实践',
    name: '医学人工智能实践',
    term: '2025-Spring',
    code: 'CS231N-MAI',
    semester: '2025春季学期',
    totalWeeks: 16,
    status: 'active',
    logoPath: null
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

const openEditDialog = (course: any) => {
  currentEditingCourse.value = course
  editForm.value = {
    name: course.title || course.name,
    term: course.term || '',
    description: course.description || '',
    logoFile: null
  }
  editDialogVisible.value = true
}

const resetEditForm = () => {
  editForm.value = {
    name: '',
    term: '',
    description: '',
    logoFile: null
  }
  currentEditingCourse.value = null
  editFormRef.value?.clearValidate()
}

const handleLogoChange = (uploadFile: UploadFile) => {
  if (uploadFile.raw) {
    // Validate file size (5MB limit)
    if (uploadFile.size && uploadFile.size > 5 * 1024 * 1024) {
      ElMessage.error('文件大小不能超过5MB')
      return
    }
    editForm.value.logoFile = uploadFile.raw
  }
}

const saveCourseEdit = async () => {
  if (!editFormRef.value) return

  try {
    await editFormRef.value.validate()

    if (!currentEditingCourse.value) return

    const token = localStorage.getItem('access_token')
    if (!token) {
      ElMessage.error('请先登录')
      return
    }

    const formData = new FormData()
    formData.append('name', editForm.value.name)
    formData.append('term', editForm.value.term)
    if (editForm.value.description) {
      formData.append('description', editForm.value.description)
    }
    if (editForm.value.logoFile) {
      formData.append('logo', editForm.value.logoFile)
    }

    const response = await fetch(
      `/api/v1/courses/${currentEditingCourse.value.id}`,
      {
        method: 'PATCH',
        headers: {
          'Authorization': `Bearer ${token}`
        },
        body: formData
      }
    )

    if (response.ok) {
      const data = await response.json()
      ElMessage.success('课程信息保存成功')

      // Update course in the list
      const courseIndex = courses.value.findIndex(c => c.id === currentEditingCourse.value.id)
      if (courseIndex >= 0) {
        courses.value[courseIndex] = {
          ...courses.value[courseIndex],
          title: data.name,
          name: data.name,
          term: data.term,
          description: data.description,
          logoPath: data.logo_path || null
        }
      }

      editDialogVisible.value = false
      resetEditForm()
    } else {
      const errorData = await response.json()
      ElMessage.error(errorData.detail || '保存失败')
    }
  } catch (error) {
    console.error('Error saving course:', error)
    ElMessage.error('保存过程中出错：' + (error as Error).message)
  }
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

const loadCourses = async () => {
  try {
    const token = localStorage.getItem('access_token')
    if (!token) {
      ElMessage.error('请先登录')
      return
    }

    const response = await fetch('/api/v1/courses/', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })

    if (response.ok) {
      const data = await response.json()
      courses.value = data.map((course: any) => ({
        id: course.id,
        title: course.name,
        name: course.name,
        term: course.term,
        code: course.code || '',
        semester: course.term || '',
        totalWeeks: 16,
        status: 'active',
        description: course.description || '',
        logoPath: course.logo_path || null
      }))
    }
  } catch (error) {
    console.error('Error loading courses:', error)
    ElMessage.error('加载课程列表失败')
  }
}

onMounted(() => {
  loadCourses()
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
  overflow: hidden;
}

.course-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.course-logo {
  margin: -24px -24px 16px -24px;
  height: 150px;
  overflow: hidden;
  background: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
}

.course-logo img {
  max-width: 100%;
  max-height: 100%;
  object-fit: cover;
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