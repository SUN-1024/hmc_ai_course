<template>
  <el-dialog v-model="visible" title="布置作业" width="600px" @close="handleClose">
    <el-form :model="form" label-width="100px">
      <el-form-item label="标题">
        <el-input v-model="form.title" />
      </el-form-item>
      <el-form-item label="说明">
        <el-input v-model="form.description_md" type="textarea" rows="4" />
      </el-form-item>
      <el-form-item label="截止时间">
        <el-date-picker
          v-model="form.due_at"
          type="datetime"
          placeholder="选择截止日期"
          value-format="YYYY-MM-DDTHH:mm:ss"
        />
      </el-form-item>
      <el-form-item label="最高分数">
        <el-input-number v-model="form.max_score" :min="0" :max="1000" />
      </el-form-item>
      <el-form-item label="提交次数">
        <el-input-number v-model="form.submit_limit" :min="1" :max="10" />
      </el-form-item>
      <el-form-item label="允许类型">
        <el-input v-model="form.allowed_types" />
      </el-form-item>
      <el-form-item label="单文件限制 (MB)">
        <el-input-number v-model="form.allowed_size_mb" :min="1" :max="200" />
      </el-form-item>
      <el-form-item label="总大小限制 (MB)">
        <el-input-number v-model="form.total_size_mb" :min="1" :max="500" />
      </el-form-item>
      <el-form-item label="评分说明">
        <el-input v-model="form.llm_rubric" type="textarea" rows="3" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="handleClose">取消</el-button>
      <el-button type="primary" :loading="loading" @click="submit">创建</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import http from '@/api/http'

const props = defineProps<{ courseId: number; weekId: number }>()
const emit = defineEmits(['close', 'created'])

const visible = ref(true)
const loading = ref(false)

const form = ref({
  title: '',
  description_md: '',
  due_at: '',
  max_score: 100,
  submit_limit: 3,
  allowed_types: '.py,.ipynb',
  allowed_size_mb: 50,
  total_size_mb: 200,
  llm_rubric: ''
})

watch(
  () => props.weekId,
  () => {
    visible.value = true
  }
)

function handleClose() {
  visible.value = false
  emit('close')
}

async function submit() {
  if (!form.value.title) {
    ElMessage.warning('请输入作业标题')
    return
  }

  loading.value = true
  try {
    await http.post('/assignments', {
      course_id: props.courseId,
      week_id: props.weekId,
      title: form.value.title,
      description_md: form.value.description_md,
      due_at: form.value.due_at || null,
      max_score: form.value.max_score,
      submit_limit: form.value.submit_limit,
      allowed_types: form.value.allowed_types,
      allowed_size_bytes: form.value.allowed_size_mb * 1024 * 1024,
      total_size_limit_bytes: form.value.total_size_mb ? form.value.total_size_mb * 1024 * 1024 : null,
      llm_rubric: form.value.llm_rubric
    })
    ElMessage.success('作业创建成功')
    emit('created')
    visible.value = false
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '创建失败')
  } finally {
    loading.value = false
  }
}
</script>
