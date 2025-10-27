<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h2>课程总览</h2>
        <p class="desc">查看已分配的课程、进入周次详情下载资料或提交作业。</p>
      </div>
      <div v-if="authStore.role === 'admin'" class="actions">
        <el-button type="primary" @click="showCourseModal = true">新建课程</el-button>
      </div>
    </div>

    <el-table :data="courses" v-loading="loading" border>
      <el-table-column prop="name" label="课程名称" />
      <el-table-column prop="term" label="学期" width="120" />
      <el-table-column label="操作" width="160">
        <template #default="{ row }">
          <el-button type="primary" link @click="goCourse(row.id)">查看详情</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showCourseModal" title="新建课程" width="480px">
      <el-form :model="courseForm" label-width="80px">
        <el-form-item label="名称">
          <el-input v-model="courseForm.name" />
        </el-form-item>
        <el-form-item label="学期">
          <el-input v-model="courseForm.term" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="courseForm.description" type="textarea" rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCourseModal = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="createCourse">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import http from '@/api/http'
import { useAuthStore } from '@/stores/auth'
import type { Course } from '@/types'

const courses = ref<Course[]>([])
const loading = ref(false)
const saving = ref(false)
const showCourseModal = ref(false)
const courseForm = reactive({ name: '', term: '', description: '' })
const router = useRouter()
const authStore = useAuthStore()

async function fetchCourses() {
  loading.value = true
  try {
    const { data } = await http.get<Course[]>('/courses')
    courses.value = data
  } finally {
    loading.value = false
  }
}

async function createCourse() {
  if (!courseForm.name || !courseForm.term) {
    ElMessage.warning('请填写课程名称和学期')
    return
  }
  saving.value = true
  try {
    await http.post('/courses', courseForm)
    ElMessage.success('课程创建成功，已自动生成 16 周目录')
    showCourseModal.value = false
    courseForm.name = ''
    courseForm.term = ''
    courseForm.description = ''
    await fetchCourses()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '创建失败')
  } finally {
    saving.value = false
  }
}

function goCourse(courseId: number) {
  router.push(`/courses/${courseId}`)
}

onMounted(fetchCourses)
</script>

<style scoped>
.page {
  background: #fff;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 12px 24px rgba(31, 45, 61, 0.08);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.desc {
  color: #909399;
}

.actions {
  display: flex;
  gap: 12px;
}
</style>
