<template>
  <div class="admin-assignments-page">
    <div class="page-header">
      <h1>作业管理</h1>
      <p class="page-description">创建和管理课程作业</p>
    </div>

    <!-- Course Selection -->
    <div class="content-section">
      <div class="section-header">
        <h2>课程选择</h2>
        <el-select v-model="selectedCourse" placeholder="选择课程" style="width: 300px">
          <el-option
            v-for="course in courses"
            :key="course.id"
            :label="course.title"
            :value="course.id"
          />
        </el-select>
      </div>
    </div>

    <!-- Assignments Management -->
    <div v-if="selectedCourse">
      <div class="content-section">
        <div class="section-header">
          <h2>作业列表</h2>
          <el-button type="primary" @click="showCreateDialog = true">
            <el-icon><Plus /></el-icon>
            创建新作业
          </el-button>
        </div>

        <el-table :data="assignments" style="width: 100%">
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="title" label="作业标题" />
          <el-table-column prop="weekNumber" label="周次" width="100">
            <template #default="scope">
              第{{ scope.row.weekNumber }}周
            </template>
          </el-table-column>
          <el-table-column prop="dueDate" label="截止日期" width="150">
            <template #default="scope">
              {{ formatDate(scope.row.dueDate) }}
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="120">
            <template #default="scope">
              <el-tag :type="getStatusType(scope.row.status)">
                {{ scope.row.status }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200">
            <template #default="scope">
              <el-button size="small" @click="editAssignment(scope.row)">编辑</el-button>
              <el-button size="small" type="primary" @click="viewSubmissions(scope.row)">
                查看提交
              </el-button>
              <el-button size="small" type="danger" @click="deleteAssignment(scope.row)">
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- Create/Edit Assignment Dialog -->
      <el-dialog
        v-model="showCreateDialog"
        :title="editingAssignment ? '编辑作业' : '创建新作业'"
        width="600px"
      >
        <el-form :model="assignmentForm" label-width="100px">
          <el-form-item label="作业标题">
            <el-input v-model="assignmentForm.title" placeholder="输入作业标题" />
          </el-form-item>
          <el-form-item label="所属周次">
            <el-select v-model="assignmentForm.weekNumber" placeholder="选择周次">
              <el-option
                v-for="week in 16"
                :key="week"
                :label="`第${week}周`"
                :value="week"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="截止日期">
            <el-date-picker
              v-model="assignmentForm.dueDate"
              type="datetime"
              placeholder="选择截止日期和时间"
              style="width: 100%"
            />
          </el-form-item>
          <el-form-item label="作业描述">
            <el-input
              v-model="assignmentForm.description"
              type="textarea"
              :rows="4"
              placeholder="输入作业详细描述和要求"
            />
          </el-form-item>
          <el-form-item label="文件限制">
            <el-input-number
              v-model="assignmentForm.maxFileSize"
              :min="1"
              :max="10"
              :step="0.5"
            />
            <span style="margin-left: 8px">MB</span>
          </el-form-item>
          <el-form-item label="允许重试">
            <el-switch v-model="assignmentForm.allowRetry" />
            <span style="margin-left: 8px">{{ assignmentForm.allowRetry ? '允许' : '不允许' }}</span>
          </el-form-item>
          <el-form-item label="最大重试次数" v-if="assignmentForm.allowRetry">
            <el-input-number
              v-model="assignmentForm.maxAttempts"
              :min="1"
              :max="5"
            />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="showCreateDialog = false">取消</el-button>
          <el-button type="primary" @click="saveAssignment">
            {{ editingAssignment ? '更新' : '创建' }}
          </el-button>
        </template>
      </el-dialog>
    </div>
    <div v-else class="empty-state">
      <el-empty description="请先选择课程开始管理作业">
        <el-button type="primary" @click="createNewCourse">创建新课程</el-button>
      </el-empty>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'

const selectedCourse = ref(1) // Default to first course
const showCreateDialog = ref(false)
const editingAssignment = ref(null)

// Mock data - in real implementation, fetch from API
const courses = ref([
  {
    id: 1,
    title: '医学人工智能实践',
    code: 'CS231N-MAI'
  }
])

const assignments = ref([
  {
    id: 1,
    title: 'Python基础编程练习',
    weekNumber: 2,
    dueDate: '2025-03-15T23:59:00',
    status: 'active',
    description: '完成Python基础语法练习，包括变量、循环、函数等',
    maxFileSize: 1,
    allowRetry: true,
    maxAttempts: 3
  },
  {
    id: 2,
    title: '数据预处理任务',
    weekNumber: 3,
    dueDate: '2025-03-22T23:59:00',
    status: 'draft',
    description: '对提供的医学数据集进行数据清洗和预处理',
    maxFileSize: 2,
    allowRetry: false,
    maxAttempts: 1
  }
])

const assignmentForm = ref({
  title: '',
  weekNumber: null,
  dueDate: null,
  description: '',
  maxFileSize: 1,
  allowRetry: true,
  maxAttempts: 3
})

const getStatusType = (status: string) => {
  const statusMap: Record<string, string> = {
    active: 'success',
    draft: 'info',
    archived: 'warning',
    inactive: 'danger'
  }
  return statusMap[status] || 'info'
}

const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleString('zh-CN')
}

const editAssignment = (assignment: any) => {
  editingAssignment.value = assignment
  assignmentForm.value = { ...assignment }
  showCreateDialog.value = true
}

const viewSubmissions = (assignment: any) => {
  ElMessage.info(`查看作业提交: ${assignment.title}`)
}

const deleteAssignment = async (assignment: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除作业"${assignment.title}"吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    // In real implementation, call API to delete
    assignments.value = assignments.value.filter(a => a.id !== assignment.id)
    ElMessage.success('作业删除成功')
  } catch {
    // User cancelled
  }
}

const saveAssignment = () => {
  if (!assignmentForm.value.title) {
    ElMessage.warning('请输入作业标题')
    return
  }

  if (editingAssignment.value) {
    // Update existing assignment
    const index = assignments.value.findIndex(a => a.id === editingAssignment.value.id)
    if (index !== -1) {
      assignments.value[index] = { ...assignmentForm.value, id: editingAssignment.value.id }
    }
    ElMessage.success('作业更新成功')
  } else {
    // Create new assignment
    const newAssignment = {
      ...assignmentForm.value,
      id: assignments.value.length + 1,
      status: 'draft'
    }
    assignments.value.push(newAssignment)
    ElMessage.success('作业创建成功')
  }

  showCreateDialog.value = false
  resetForm()
}

const resetForm = () => {
  assignmentForm.value = {
    title: '',
    weekNumber: null,
    dueDate: null,
    description: '',
    maxFileSize: 1,
    allowRetry: true,
    maxAttempts: 3
  }
  editingAssignment.value = null
}

const createNewCourse = () => {
  ElMessage.info('创建新课程功能开发中')
}

onMounted(() => {
  // Fetch courses and assignments from API
  console.log('AdminAssignmentsPage mounted')
})
</script>

<style scoped>
.admin-assignments-page {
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

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

@media (max-width: 768px) {
  .admin-assignments-page {
    padding: 16px;
  }

  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }
}
</style>