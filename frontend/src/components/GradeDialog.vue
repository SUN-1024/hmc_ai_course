<template>
  <el-dialog v-model="visible" title="评分" width="520px" @close="handleClose">
    <el-form :model="form" label-width="100px">
      <el-form-item label="分数">
        <el-input-number v-model="form.score" :min="0" :max="assignment?.max_score || 100" />
      </el-form-item>
      <el-form-item label="评语">
        <el-input v-model="form.feedback_md" type="textarea" rows="4" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="handleClose">取消</el-button>
      <el-button type="primary" :loading="loading" @click="submit">保存</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import http from '@/api/http'
import type { Assignment, Submission } from '@/types'

const props = defineProps<{
  assignment: Assignment | null
  submission: Submission | null
}>()

const emit = defineEmits(['close', 'saved'])

const visible = ref(true)
const loading = ref(false)

const form = ref({
  score: 0,
  feedback_md: ''
})

watch(
  () => props.submission?.id,
  (id) => {
    if (!id) return
    visible.value = true
    form.value.score = props.submission?.grade?.score ?? 0
    form.value.feedback_md = props.submission?.grade?.feedback_md ?? ''
  },
  { immediate: true }
)

function handleClose() {
  visible.value = false
  emit('close')
}

async function submit() {
  if (!props.submission) return
  loading.value = true
  try {
    await http.post(`/submissions/${props.submission.id}/grade`, {
      score: form.value.score,
      feedback_md: form.value.feedback_md
    })
    ElMessage.success('评分已保存')
    emit('saved')
    visible.value = false
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '评分失败')
  } finally {
    loading.value = false
  }
}
</script>
