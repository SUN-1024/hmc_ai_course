<template>
  <el-dialog v-model="visible" title="上传资料" width="520px" @close="handleClose">
    <el-form :model="form" label-width="80px">
      <el-form-item label="标题">
        <el-input v-model="form.title" />
      </el-form-item>
      <el-form-item label="资料类型">
        <el-select v-model="form.materialType" placeholder="选择资料类型">
          <el-option label="幻灯片" value="slides" />
          <el-option label="讲义" value="lecture_notes" />
          <el-option label="阅读材料" value="reading" />
          <el-option label="练习" value="exercise" />
          <el-option label="答案" value="solution" />
          <el-option label="代码" value="code" />
          <el-option label="数据" value="data" />
          <el-option label="视频" value="video" />
          <el-option label="音频" value="audio" />
          <el-option label="其他" value="other" />
        </el-select>
      </el-form-item>
      <el-form-item label="说明">
        <el-input v-model="form.description" type="textarea" rows="3" />
      </el-form-item>
      <el-form-item label="链接">
        <el-input v-model="form.link" placeholder="可选，外部链接 URL" />
      </el-form-item>
      <el-form-item label="文件">
        <el-upload
          ref="uploadRef"
          :auto-upload="false"
          :limit="1"
          :on-change="onFileChange"
          :before-remove="() => true"
        >
          <el-button type="primary">选择文件</el-button>
          <template #tip>
            <div class="el-upload__tip">支持任意附件，文件或链接需至少提供一项</div>
          </template>
        </el-upload>
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="handleClose">取消</el-button>
      <el-button type="primary" :loading="loading" @click="submit">上传</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { ElMessage, UploadInstance, UploadRawFile } from 'element-plus'
import http from '@/api/http'

const props = defineProps<{ courseId: number; weekId: number }>()
const emit = defineEmits(['close', 'uploaded'])

const visible = ref(true)
const loading = ref(false)
const uploadRef = ref<UploadInstance>()
const selectedFile = ref<UploadRawFile | null>(null)

const form = ref({
  title: '',
  materialType: 'other',
  description: '',
  link: ''
})

watch(
  () => props.weekId,
  () => {
    visible.value = true
  }
)

function onFileChange(file: { raw: UploadRawFile }) {
  selectedFile.value = file.raw
}

function handleClose() {
  visible.value = false
  emit('close')
}

async function submit() {
  if (!form.value.title) {
    ElMessage.warning('请输入标题')
    return
  }
  if (!selectedFile.value && !form.value.link) {
    ElMessage.warning('请上传文件或填写链接')
    return
  }

  const formData = new FormData()
  formData.append('title', form.value.title)
  formData.append('material_type', form.value.materialType)
  if (form.value.description) formData.append('description_md', form.value.description)
  if (form.value.link) formData.append('link_url', form.value.link)
  if (selectedFile.value) formData.append('file', selectedFile.value)

  loading.value = true
  try {
    await http.post(
      `/courses/${props.courseId}/weeks/${props.weekId}/materials`,
      formData,
      {
        headers: { 'Content-Type': 'multipart/form-data' }
      }
    )
    ElMessage.success('上传成功')
    emit('uploaded')
    visible.value = false
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '上传失败')
  } finally {
    loading.value = false
  }
}
</script>
