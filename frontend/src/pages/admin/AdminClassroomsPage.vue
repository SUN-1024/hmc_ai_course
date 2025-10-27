<template>
  <div class="page" v-loading="loading">
    <div class="page-header">
      <h2>班级管理</h2>
      <el-button type="primary" @click="showCreate = true">新建班级</el-button>
    </div>

    <el-table :data="classrooms" border stripe>
      <el-table-column prop="name" label="班级名称" />
      <el-table-column prop="code" label="班级编码" />
      <el-table-column label="成员数量" width="140">
        <template #default="{ row }">
          {{ row.members?.length || 0 }}
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showCreate" title="新建班级" width="460px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="名称">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="编码">
          <el-input v-model="form.code" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="createClassroom">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import http from '@/api/http'
import type { Classroom, ClassroomDetail } from '@/types'

const classrooms = ref<ClassroomDetail[]>([])
const loading = ref(false)
const saving = ref(false)
const showCreate = ref(false)

const form = reactive({
  name: '',
  code: ''
})

async function fetchClassrooms() {
  loading.value = true
  try {
    const { data } = await http.get<Classroom[]>('/classrooms')
    const details = await Promise.all(
      data.map(async (classroom) => {
        const detailResp = await http.get<ClassroomDetail>(`/classrooms/${classroom.id}`)
        return detailResp.data
      })
    )
    classrooms.value = details
  } finally {
    loading.value = false
  }
}

async function createClassroom() {
  if (!form.name || !form.code) {
    ElMessage.warning('请填写名称和编码')
    return
  }
  saving.value = true
  try {
    await http.post('/classrooms', form)
    ElMessage.success('创建成功')
    showCreate.value = false
    await fetchClassrooms()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '创建失败')
  } finally {
    saving.value = false
  }
}

fetchClassrooms()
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
</style>
