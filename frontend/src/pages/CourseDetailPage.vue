<template>
  <div class="page" v-loading="loading">
    <el-page-header @back="goBack">
      <template #title>
        <div class="header-title">{{ course?.name }}</div>
      </template>
      <template #content>
        <span class="header-sub">学期：{{ course?.term }}</span>
      </template>
    </el-page-header>

    <el-alert
      v-if="course?.description"
      class="mt"
      type="info"
      :closable="false"
      :title="course?.description"
    />

    <el-collapse v-model="activeWeeks" class="mt">
      <el-collapse-item
        v-for="week in weeks"
        :key="week.id"
        :title="`第 ${week.week_no} 周 ${week.title ? ' - ' + week.title : ''}`"
        :name="String(week.id)"
      >
        <div class="week-meta">
          <el-tag size="small">状态：{{ week.status }}</el-tag>
          <span v-if="week.open_at">开放：{{ formatDate(week.open_at) }}</span>
          <span v-if="week.close_at">截止：{{ formatDate(week.close_at) }}</span>
        </div>
        <div class="section">
          <div class="section-header">
            <h4>资料</h4>
            <el-button
              v-if="canManage"
              type="primary"
              link
              @click="openMaterialDialog(week.id)"
            >上传资料</el-button>
          </div>
          <el-empty v-if="materialsMap[week.id]?.length === 0" description="暂无资料" />
          <el-timeline v-else>
            <el-timeline-item
              v-for="material in materialsMap[week.id]"
              :key="material.id"
              :timestamp="formatDate(material.created_at)"
            >
              <div class="material-item">
                <div>
                  <strong>{{ material.title }}</strong>
                  <div class="material-desc" v-html="renderMarkdown(material.description_md)" />
                </div>
                <div class="material-actions">
                  <el-button
                    v-if="material.file_path"
                    type="primary"
                    link
                    @click="downloadMaterial(material.id, material.title)"
                  >下载附件 (v{{ material.version }})</el-button>
                  <el-link
                    v-if="material.link_url"
                    :href="material.link_url"
                    target="_blank"
                    type="primary"
                  >外部链接</el-link>
                </div>
              </div>
            </el-timeline-item>
          </el-timeline>
        </div>

        <div class="section">
          <div class="section-header">
            <h4>作业</h4>
            <el-button
              v-if="canManage"
              type="primary"
              link
              @click="openAssignmentDialog(week.id)"
            >布置作业</el-button>
          </div>
          <el-empty v-if="assignmentsMap[week.id]?.length === 0" description="暂无作业" />
          <el-table v-else :data="assignmentsMap[week.id]">
            <el-table-column prop="title" label="作业标题" />
            <el-table-column prop="due_at" label="截止时间" width="200">
              <template #default="{ row }">
                {{ row.due_at ? formatDate(row.due_at) : '无限制' }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="240">
              <template #default="{ row }">
                <el-button type="primary" link @click="goAssignment(row.id)">查看详情</el-button>
                <el-button
                  v-if="isStudent"
                  type="primary"
                  link
                  @click="openSubmissionDialog(row)">
                  提交作业
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-collapse-item>
    </el-collapse>

    <material-upload-dialog
      v-if="materialDialog.visible"
      :course-id="materialDialog.courseId"
      :week-id="materialDialog.weekId"
      @close="materialDialog.visible = false"
      @uploaded="handleMaterialUploaded"
    />

    <assignment-dialog
      v-if="assignmentDialog.visible"
      :course-id="courseId"
      :week-id="assignmentDialog.weekId"
      @close="assignmentDialog.visible = false"
      @created="handleAssignmentCreated"
    />

    <submission-dialog
      v-if="submissionDialog.visible"
      :assignment="submissionDialog.assignment"
      @close="submissionDialog.visible = false"
      @submitted="handleSubmission"
    />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'
import http from '@/api/http'
import { useAuthStore } from '@/stores/auth'
import type { Assignment, Course, CourseWeek, Material } from '@/types'
import MaterialUploadDialog from '@/components/MaterialUploadDialog.vue'
import AssignmentDialog from '@/components/AssignmentDialog.vue'
import SubmissionDialog from '@/components/SubmissionDialog.vue'

const props = defineProps<{ courseId: string }>()

const course = ref<Course | null>(null)
const weeks = ref<CourseWeek[]>([])
const loading = ref(false)
const activeWeeks = ref<string[]>([])
const materialsMap = reactive<Record<number, Material[]>>({})
const assignmentsMap = reactive<Record<number, Assignment[]>>({})

const materialDialog = reactive({ visible: false, weekId: 0, courseId: 0 })
const assignmentDialog = reactive({ visible: false, weekId: 0 })
const submissionDialog = reactive<{ visible: boolean; assignment: Assignment | null }>({
  visible: false,
  assignment: null
})

const authStore = useAuthStore()
const router = useRouter()

const courseId = computed(() => Number(props.courseId))
const canManage = computed(() => ['admin', 'teacher', 'ta'].includes(authStore.role || ''))
const isStudent = computed(() => authStore.role === 'student')

function formatDate(value?: string | null) {
  return value ? dayjs(value).format('YYYY-MM-DD HH:mm') : ''
}

function renderMarkdown(md?: string | null) {
  if (!md) return ''
  return md.replace(/\n/g, '<br/>')
}

async function fetchCourseDetail() {
  loading.value = true
  try {
    const [courseResp, weeksResp] = await Promise.all([
      http.get<Course>(`/courses/${courseId.value}`),
      http.get<CourseWeek[]>(`/courses/${courseId.value}/weeks`)
    ])
    course.value = courseResp.data
    weeks.value = weeksResp.data
    activeWeeks.value = weeks.value.slice(0, 1).map((w) => String(w.id))

    await Promise.all(
      weeks.value.map(async (week) => {
        const [materialsResp, assignmentsResp] = await Promise.all([
          http.get<Material[]>(`/courses/${courseId.value}/weeks/${week.id}/materials`),
          http.get<Assignment[]>(`/assignments/course/${courseId.value}`, {
            params: { week_id: week.id }
          })
        ])
        materialsMap[week.id] = materialsResp.data
        assignmentsMap[week.id] = assignmentsResp.data
      })
    )
  } finally {
    loading.value = false
  }
}

function goBack() {
  router.back()
}

function openMaterialDialog(weekId: number) {
  materialDialog.weekId = weekId
  materialDialog.courseId = courseId.value
  materialDialog.visible = true
}

function openAssignmentDialog(weekId: number) {
  assignmentDialog.weekId = weekId
  assignmentDialog.visible = true
}

function openSubmissionDialog(assignment: Assignment) {
  submissionDialog.assignment = assignment
  submissionDialog.visible = true
}

async function handleMaterialUploaded() {
  materialDialog.visible = false
  await fetchCourseDetail()
}

async function handleAssignmentCreated() {
  assignmentDialog.visible = false
  await fetchCourseDetail()
}

async function handleSubmission() {
  submissionDialog.visible = false
  ElMessage.success('提交成功，可在作业详情查看记录')
}

function goAssignment(assignmentId: number) {
  router.push({ name: 'AssignmentDetail', params: { assignmentId } })
}

async function downloadMaterial(materialId: number, title: string) {
  try {
    const { data } = await http.get(`/courses/materials/${materialId}/download`, {
      responseType: 'blob'
    })
    const blob = new Blob([data])
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = title
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '下载失败')
  }
}

onMounted(fetchCourseDetail)
</script>

<style scoped>
.page {
  background: #fff;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 12px 24px rgba(31, 45, 61, 0.08);
}

.header-title {
  font-size: 20px;
  font-weight: 600;
}

.header-sub {
  color: #909399;
}

.mt {
  margin-top: 16px;
}

.week-meta {
  display: flex;
  gap: 16px;
  align-items: center;
  margin-bottom: 12px;
}

.section {
  margin-bottom: 24px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.material-item {
  display: flex;
  justify-content: space-between;
  gap: 16px;
}

.material-desc {
  color: #606266;
  font-size: 14px;
}

.material-actions {
  display: flex;
  gap: 12px;
}
</style>
