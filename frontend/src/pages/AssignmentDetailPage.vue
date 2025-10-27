<template>
  <div class="page" v-loading="loading">
    <el-page-header @back="goBack">
      <template #title>
        <div class="header-title">{{ assignment?.title }}</div>
      </template>
      <template #content>
        <span class="header-sub">截止：{{ assignment?.due_at ? formatDate(assignment?.due_at) : '无限制' }}</span>
      </template>
      <template #extra>
        <el-button
          v-if="canManage"
          type="primary"
          @click="downloadBatch"
        >按班级打包下载</el-button>
      </template>
    </el-page-header>

    <el-row :gutter="16" class="mt">
      <el-col v-if="canManage" :span="16">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>提交列表</span>
              <el-select v-model="selectedClassroom" placeholder="按班级筛选" clearable style="width: 220px">
                <el-option
                  v-for="classroom in classrooms"
                  :key="classroom.id"
                  :label="classroom.name"
                  :value="classroom.id"
                />
              </el-select>
            </div>
          </template>

          <el-table :data="filteredSubmissions" border stripe>
            <el-table-column label="学生" width="220">
              <template #default="{ row }">
                <div class="student-cell">
                  <strong>{{ row.student?.full_name || row.student?.username || row.student_id }}</strong>
                  <span class="student-meta" v-if="row.student_classroom_ids?.length">
                    班级：{{ row.student_classroom_ids.map((id) => classroomNameMap[id] || id).join(', ') }}
                  </span>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="version" label="版本" width="80" />
            <el-table-column prop="submitted_at" label="提交时间" width="200">
              <template #default="{ row }">{{ formatDate(row.submitted_at) }}</template>
            </el-table-column>
            <el-table-column label="文件">
              <template #default="{ row }">
                <el-link
                  v-for="file in row.files"
                  :key="file.id"
                  type="primary"
                  class="mr"
                  @click="downloadFile(row.id, file.id, file.file_name)"
                >{{ file.file_name }}</el-link>
              </template>
            </el-table-column>
            <el-table-column label="得分" width="100">
              <template #default="{ row }">
                {{ row.grade?.score ?? '-' }} / {{ assignment?.max_score }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="220">
              <template #default="{ row }">
                <el-button type="primary" link @click="openGrade(row)">评分</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="canManage ? 8 : 12" :style="canManage ? {} : { margin: '0 auto' }">
        <el-card shadow="hover">
          <template #header>
            <span>我的提交</span>
          </template>
          <el-button type="primary" class="w-full" @click="openSubmissionDialog">提交作业</el-button>
          <el-divider />
          <el-timeline v-if="mySubmissions.length">
            <el-timeline-item
              v-for="submission in mySubmissions"
              :key="submission.id"
              :timestamp="formatDate(submission.submitted_at)"
              :color="submission.status === 'graded' ? '#13ce66' : '#409eff'"
            >
              <div>
                <strong>版本 {{ submission.version }}</strong>
                <p>得分：{{ submission.grade?.score ?? '-' }}</p>
                <p>评语：{{ submission.grade?.feedback_md || '暂无' }}</p>
              </div>
            </el-timeline-item>
          </el-timeline>
          <el-empty v-else description="尚未提交" />
        </el-card>
      </el-col>
    </el-row>

    <submission-dialog
      v-if="submissionDialog.visible"
      :assignment="submissionDialog.assignment"
      @close="submissionDialog.visible = false"
      @submitted="handleSubmitted"
    />

    <grade-dialog
      v-if="gradeDialog.visible"
      :assignment="assignment"
      :submission="gradeDialog.submission"
      @close="gradeDialog.visible = false"
      @saved="handleGradeSaved"
    />
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'
import http from '@/api/http'
import { useAuthStore } from '@/stores/auth'
import type { Assignment, Classroom, Submission } from '@/types'
import SubmissionDialog from '@/components/SubmissionDialog.vue'
import GradeDialog from '@/components/GradeDialog.vue'

const props = defineProps<{ assignmentId: string }>()

const router = useRouter()
const authStore = useAuthStore()

const assignment = ref<Assignment | null>(null)
const submissions = ref<Submission[]>([])
const mySubmissions = ref<Submission[]>([])
const classrooms = ref<Classroom[]>([])
const selectedClassroom = ref<number | null>(null)
const loading = ref(false)
const submissionDialog = reactive<{ visible: boolean; assignment: Assignment | null }>({
  visible: false,
  assignment: null
})
const gradeDialog = reactive<{ visible: boolean; submission: Submission | null }>({
  visible: false,
  submission: null
})

const canManage = computed(() => ['admin', 'teacher', 'ta'].includes(authStore.role || ''))

const classroomNameMap = computed<Record<number, string>>(() => {
  const map: Record<number, string> = {}
  classrooms.value.forEach((classroom) => {
    map[classroom.id] = classroom.name
  })
  return map
})

const filteredSubmissions = computed(() => {
  if (!selectedClassroom.value) return submissions.value
  return submissions.value.filter((submission) =>
    Boolean(submission.student_classroom_ids?.includes(selectedClassroom.value as number))
  )
})

function goBack() {
  router.back()
}

function formatDate(value?: string | null) {
  return value ? dayjs(value).format('YYYY-MM-DD HH:mm') : ''
}

async function fetchData() {
  loading.value = true
  try {
    const assignmentId = Number(props.assignmentId)
    const [assignmentResp, submissionsResp, myResp] = await Promise.all([
      http.get<Assignment>(`/assignments/${assignmentId}`),
      canManage.value ? http.get<Submission[]>(`/submissions/assignments/${assignmentId}`) : Promise.resolve({ data: [] as Submission[] }),
      http.get<Submission[]>(`/submissions/assignments/${assignmentId}/me`)
    ])

    assignment.value = assignmentResp.data
    if (canManage.value) submissions.value = submissionsResp.data
    mySubmissions.value = myResp.data

    if (canManage.value) {
      const { data } = await http.get<Classroom[]>('/classrooms')
      classrooms.value = data
    }
  } finally {
    loading.value = false
  }
}

function openSubmissionDialog() {
  if (!assignment.value) return
  submissionDialog.assignment = assignment.value
  submissionDialog.visible = true
}

async function handleSubmitted() {
  submissionDialog.visible = false
  await fetchData()
}

function openGrade(submission: Submission) {
  gradeDialog.visible = true
  gradeDialog.submission = submission
}

async function handleGradeSaved() {
  gradeDialog.visible = false
  await fetchData()
}

async function downloadFile(submissionId: number, fileId: number, filename: string) {
  try {
    const { data } = await http.get(`/submissions/${submissionId}/files/${fileId}/download`, {
      responseType: 'blob'
    })
    const url = window.URL.createObjectURL(new Blob([data]))
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '下载失败')
  }
}

async function downloadBatch() {
  if (!assignment.value) return
  try {
    const { data } = await http.get(`/submissions/assignments/${assignment.value.id}/batch-download`, {
      params: { classroom_id: selectedClassroom.value ?? undefined },
      responseType: 'blob'
    })
    const url = window.URL.createObjectURL(new Blob([data]))
    const link = document.createElement('a')
    link.href = url
    link.download = `assignment-${assignment.value.id}-submissions.zip`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    ElMessage.success('开始下载')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '下载失败')
  }
}

watch(
  [() => props.assignmentId, () => authStore.role],
  async () => {
    await fetchData()
  },
  { immediate: true }
)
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

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.w-full {
  width: 100%;
  margin-bottom: 12px;
}

.mr {
  margin-right: 12px;
}

.student-cell {
  display: flex;
  flex-direction: column;
}

.student-meta {
  font-size: 12px;
  color: #909399;
}
</style>
