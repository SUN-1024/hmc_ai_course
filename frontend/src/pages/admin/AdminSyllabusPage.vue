<template>
  <div class="admin-syllabus-page">
    <div class="page-header">
      <h1>教学大纲管理</h1>
      <p class="page-description">编辑16周课程内容和学习目标</p>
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

    <!-- Syllabus Editor -->
    <div class="content-section" v-if="selectedCourse">
      <div class="section-header">
        <h2>课程大纲编辑</h2>
        <div class="header-actions">
          <el-button @click="resetChanges">重置更改</el-button>
          <el-button type="primary" @click="saveSyllabus">保存大纲</el-button>
        </div>
      </div>

      <!-- Phase Navigation -->
      <div class="phase-navigation">
        <el-tabs v-model="activePhase" type="card">
          <el-tab-pane label="第一阶段：基础入门 (第1-4周)" name="foundation">
            <div class="weeks-container">
              <div
                v-for="week in foundationWeeks"
                :key="week.number"
                class="week-editor"
              >
                <WeekEditor :week="week" @update="updateWeek" />
              </div>
            </div>
          </el-tab-pane>
          <el-tab-pane label="第二阶段：核心概念 (第5-8周)" name="core">
            <div class="weeks-container">
              <div
                v-for="week in coreWeeks"
                :key="week.number"
                class="week-editor"
              >
                <WeekEditor :week="week" @update="updateWeek" />
              </div>
            </div>
          </el-tab-pane>
          <el-tab-pane label="第三阶段：应用实践 (第9-12周)" name="application">
            <div class="weeks-container">
              <div
                v-for="week in applicationWeeks"
                :key="week.number"
                class="week-editor"
              >
                <WeekEditor :week="week" @update="updateWeek" />
              </div>
            </div>
          </el-tab-pane>
          <el-tab-pane label="第四阶段：综合应用 (第13-16周)" name="integration">
            <div class="weeks-container">
              <div
                v-for="week in integrationWeeks"
                :key="week.number"
                class="week-editor"
              >
                <WeekEditor :week="week" @update="updateWeek" />
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>

    <!-- Empty State -->
    <div class="empty-state" v-else>
      <el-empty description="请先选择课程开始编辑教学大纲">
        <el-button type="primary" @click="createNewCourse">创建新课程</el-button>
      </el-empty>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import WeekEditor from './components/WeekEditor.vue'

const selectedCourse = ref(1) // Default to first course
const activePhase = ref('foundation')

// Mock data - in real implementation, fetch from API
const courses = ref([
  {
    id: 1,
    title: '医学人工智能实践',
    code: 'CS231N-MAI'
  }
])

// Mock syllabus data - in real implementation, fetch from API
const syllabus = ref([
  {
    number: 1,
    topic: '我的人工智能第一堂课',
    status: 'completed',
    objectives: [
      '了解人工智能的基本概念和发展历程',
      '理解AI在医学领域的应用前景',
      '掌握课程学习方法和要求'
    ],
    generalMaterials: [
      '课程介绍PPT',
      '人工智能发展简史',
      '医学AI应用案例集'
    ],
    targetedMaterials: [
      '补充阅读材料',
      '进阶学习指南'
    ],
    assignments: [
      '阅读指定文献并撰写学习心得',
      '完成AI基础知识测试'
    ]
  },
  // ... include all 16 weeks from SyllabusPage.vue
])

// Computed properties for phase grouping
const foundationWeeks = computed(() => syllabus.value.slice(0, 4))
const coreWeeks = computed(() => syllabus.value.slice(4, 8))
const applicationWeeks = computed(() => syllabus.value.slice(8, 12))
const integrationWeeks = computed(() => syllabus.value.slice(12, 16))

const updateWeek = (updatedWeek: any) => {
  const index = syllabus.value.findIndex(w => w.number === updatedWeek.number)
  if (index !== -1) {
    syllabus.value[index] = { ...updatedWeek }
  }
}

const saveSyllabus = async () => {
  try {
    const token = localStorage.getItem('access_token')
    if (!token) {
      ElMessage.error('请先登录')
      return
    }

    // Prepare weeks data for API
    const weeksToSave = syllabus.value.map(week => ({
      week_no: week.number,
      topic: week.topic,
      status: week.status,
      description: week.description,
      objectives: week.objectives || [],
      keyConcepts: week.keyConcepts || [],
      prerequisites: week.prerequisites || [],
      estimatedStudyTime: week.estimatedStudyTime || 0,
      difficultyLevel: week.difficultyLevel || 'beginner'
    }))

    // Send to API
    const response = await fetch(`/api/v1/courses/${selectedCourse.value}/weeks/batch`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(weeksToSave)
    })

    if (response.ok) {
      const data = await response.json()
      ElMessage.success(`成功保存${data.updated_count}周的教学大纲`)
    } else {
      const errorData = await response.json()
      ElMessage.error(errorData.detail || '保存失败')
    }
  } catch (error) {
    console.error('Error saving syllabus:', error)
    ElMessage.error('保存过程中出错：' + (error as Error).message)
  }
}

const resetChanges = () => {
  ElMessage.info('重置更改功能开发中')
}

const createNewCourse = () => {
  ElMessage.info('创建新课程功能开发中')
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
      courses.value = data
      if (data.length > 0 && !selectedCourse.value) {
        selectedCourse.value = data[0].id
      }
    }
  } catch (error) {
    console.error('Error loading courses:', error)
    ElMessage.error('加载课程列表失败')
  }
}

const loadSyllabus = async () => {
  if (!selectedCourse.value) return

  try {
    const token = localStorage.getItem('access_token')
    if (!token) return

    const response = await fetch(`/api/v1/courses/${selectedCourse.value}/weeks`, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })

    if (response.ok) {
      const data = await response.json()
      // Transform API response to component format
      syllabus.value = data.map((week: any) => ({
        number: week.week_no,
        topic: week.topic || '',
        status: week.status || 'draft',
        description: week.description || '',
        objectives: week.learning_objectives || [],
        keyConcepts: week.key_concepts || [],
        prerequisites: week.prerequisites || [],
        generalMaterials: week.general_materials || [],
        targetedMaterials: week.targeted_materials || [],
        assignments: week.assignments || [],
        estimatedStudyTime: week.estimated_study_time || 0,
        difficultyLevel: week.difficulty_level || 'beginner'
      }))
    }
  } catch (error) {
    console.error('Error loading syllabus:', error)
    // Keep using mock data on error
  }
}

onMounted(() => {
  // Load courses first
  loadCourses()
})

watch(selectedCourse, () => {
  // Load syllabus when course changes
  loadSyllabus()
})
</script>

<style scoped>
.admin-syllabus-page {
  padding: 24px;
  max-width: 1400px;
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

.header-actions {
  display: flex;
  gap: 12px;
}

.phase-navigation {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.weeks-container {
  display: flex;
  flex-direction: column;
  gap: 24px;
  margin-top: 20px;
}

.week-editor {
  border: 1px solid #e1e8ed;
  border-radius: 8px;
  overflow: hidden;
}

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

@media (max-width: 768px) {
  .admin-syllabus-page {
    padding: 16px;
  }

  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }

  .header-actions {
    width: 100%;
    justify-content: flex-end;
  }
}
</style>