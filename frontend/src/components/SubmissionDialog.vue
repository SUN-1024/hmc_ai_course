<template>
  <el-dialog v-model="visible" :title="`提交作业 - ${assignment.title}`" width="640px" @close="handleClose">
    <div class="assignment-meta">
      <p>截止时间：{{ assignment.due_at ? formatDate(assignment.due_at) : '无限制' }}</p>
      <p>允许文件类型：{{ assignment.allowed_types }}</p>
      <p>单文件限制：{{ (assignment.allowed_size_bytes / (1024 * 1024)).toFixed(0) }} MB</p>
      <p v-if="assignment.total_size_limit_bytes">
        总大小限制：{{ (assignment.total_size_limit_bytes / (1024 * 1024)).toFixed(0) }} MB
      </p>
    </div>

    <el-form :model="form" label-width="80px">
      <el-form-item label="说明">
        <el-input v-model="form.comment" type="textarea" rows="3" />
      </el-form-item>
      <el-form-item label="上传文件">
        <el-upload
          ref="uploadRef"
          :auto-upload="false"
          multiple
          drag
          :file-list="fileList"
          :on-change="onFileChange"
          :on-remove="onFileRemove"
          :on-exceed="onExceed"
        >
          <i class="el-icon-upload" />
          <div class="el-upload__text">将文件拖到此处，或 <em>点击上传</em></div>
          <div class="el-upload__tip">支持 {{ assignment.allowed_types }}，可多文件上传</div>
        </el-upload>
      </el-form-item>
    </el-form>

    <div class="history">
      <h4>历史提交</h4>
      <el-empty v-if="history.length === 0" description="暂无历史" />
      <el-timeline v-else>
        <el-timeline-item
          v-for="submission in history"
          :key="submission.id"
          :timestamp="formatDate(submission.submitted_at)"
          :color="submission.status === 'graded' ? '#13ce66' : '#409eff'"
        >
          <div class="history-item">
            <div>
              <strong>版本 {{ submission.version }}</strong>
              <div class="files">
                <el-tag
                  v-for="file in submission.files"
                  :key="file.id"
                  size="small"
                  class="mr"
                >{{ file.file_name }}</el-tag>
              </div>
              <p v-if="submission.grade">
                得分：{{ submission.grade.score ?? '-' }}；点评：{{ submission.grade.feedback_md || '暂无' }}
              </p>
            </div>
          </div>
        </el-timeline-item>
      </el-timeline>
    </div>

    <template #footer>
      <el-button @click="handleClose">取消</el-button>
      <el-button type="primary" :loading="loading" @click="submit">提交</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { ElMessage, UploadInstance, UploadUserFile } from 'element-plus'
import dayjs from 'dayjs'
import http from '@/api/http'
import type { Assignment, Submission } from '@/types'

const props = defineProps<{ assignment: Assignment | null }>()
const emit = defineEmits(['close', 'submitted'])

const visible = ref(true)
const loading = ref(false)
const uploadRef = ref<UploadInstance>()
const fileList = ref<UploadUserFile[]>([])
const history = ref<Submission[]>([])

const form = ref({ comment: '' })

watch(
  () => props.assignment?.id,
  async (id) => {
    if (id) {
      visible.value = true
      await fetchHistory(id)
    }
  },
  { immediate: true }
)

function handleClose() {
  visible.value = false
  emit('close')
}

function onFileChange(file: UploadUserFile) {
  fileList.value = [...(uploadRef.value?.uploadFiles || [])]
}

function onFileRemove() {
  fileList.value = [...(uploadRef.value?.uploadFiles || [])]
}

function onExceed() {
  ElMessage.warning('将覆盖已有文件，请注意检查上传列表')
}

function formatDate(value?: string | null) {
  return value ? dayjs(value).format('YYYY-MM-DD HH:mm') : ''
}

async function fetchHistory(assignmentId: number) {
  const { data } = await http.get<Submission[]>(`/submissions/assignments/${assignmentId}/me`)
  history.value = data
}

async function submit() {
  if (!props.assignment) return
  if (fileList.value.length === 0) {
    ElMessage.warning('请选择要上传的作业文件')
    return
  }

  const formData = new FormData()
  if (form.value.comment) formData.append('comment', form.value.comment)
  ;(uploadRef.value?.uploadFiles || []).forEach((item) => {
    if (item.raw) {
      formData.append('files', item.raw)
    }
  })

  loading.value = true
  try {
    await http.post(`/submissions/assignments/${props.assignment.id}`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    ElMessage.success('提交成功')
    await fetchHistory(props.assignment.id)
    emit('submitted')
    visible.value = false
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '提交失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  if (props.assignment?.id) {
    fetchHistory(props.assignment.id)
  }
})
</script>

<style scoped>
.assignment-meta {
  background: #f5f7fa;
  padding: 12px 16px;
  border-radius: 8px;
  margin-bottom: 16px;
  color: #606266;
}

.history {
  margin-top: 24px;
}

.history-item {
  background: #f7f8fa;
  padding: 12px 16px;
  border-radius: 8px;
}

.files {
  margin-top: 8px;
}

.mr {
  margin-right: 8px;
}
</style>
