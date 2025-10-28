<template>
  <div class="week-editor">
    <div class="week-header">
      <div class="week-title">
        <h3>第{{ week.number }}周</h3>
        <el-input
          v-model="localWeek.topic"
          placeholder="输入周次主题"
          class="topic-input"
        />
      </div>
      <div class="week-status">
        <el-select v-model="localWeek.status" placeholder="选择状态">
          <el-option label="已完成" value="completed" />
          <el-option label="进行中" value="in_progress" />
          <el-option label="待开始" value="upcoming" />
        </el-select>
      </div>
    </div>

    <div class="week-content">
      <!-- Week Description -->
      <div class="section">
        <div class="section-header">
          <h4>周次描述</h4>
        </div>
        <el-input
          v-model="localWeek.description"
          type="textarea"
          :rows="3"
          placeholder="输入本周课程描述"
          @change="emitUpdate"
        />
      </div>

      <!-- Learning Objectives -->
      <div class="section">
        <div class="section-header">
          <h4>学习目标</h4>
          <el-button type="text" size="small" @click="addObjective">
            <el-icon><Plus /></el-icon>
            添加目标
          </el-button>
        </div>
        <div class="list-editor">
          <div
            v-for="(objective, index) in localWeek.objectives"
            :key="index"
            class="list-item"
          >
            <el-input
              v-model="localWeek.objectives[index]"
              placeholder="输入学习目标"
              @change="emitUpdate"
            />
            <el-button
              type="danger"
              text
              size="small"
              @click="removeObjective(index)"
            >
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
        </div>
      </div>

      <!-- Key Concepts -->
      <div class="section">
        <div class="section-header">
          <h4>核心概念</h4>
          <el-button type="text" size="small" @click="addKeyConcept">
            <el-icon><Plus /></el-icon>
            添加概念
          </el-button>
        </div>
        <div class="list-editor">
          <div
            v-for="(concept, index) in localWeek.keyConcepts"
            :key="index"
            class="list-item"
          >
            <el-input
              v-model="localWeek.keyConcepts[index]"
              placeholder="输入核心概念"
              @change="emitUpdate"
            />
            <el-button
              type="danger"
              text
              size="small"
              @click="removeKeyConcept(index)"
            >
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
        </div>
      </div>

      <!-- Prerequisites -->
      <div class="section">
        <div class="section-header">
          <h4>前置知识</h4>
          <el-button type="text" size="small" @click="addPrerequisite">
            <el-icon><Plus /></el-icon>
            添加知识
          </el-button>
        </div>
        <div class="list-editor">
          <div
            v-for="(prerequisite, index) in localWeek.prerequisites"
            :key="index"
            class="list-item"
          >
            <el-input
              v-model="localWeek.prerequisites[index]"
              placeholder="输入前置知识"
              @change="emitUpdate"
            />
            <el-button
              type="danger"
              text
              size="small"
              @click="removePrerequisite(index)"
            >
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
        </div>
      </div>

      <!-- Study Settings -->
      <div class="section">
        <div class="section-header">
          <h4>学习设置</h4>
        </div>
        <div class="study-settings">
          <div class="setting-item">
            <label>预计学习时间 (分钟)</label>
            <el-input-number
              v-model="localWeek.estimatedStudyTime"
              :min="0"
              :max="480"
              placeholder="输入预计学习时间"
              @change="emitUpdate"
            />
          </div>
          <div class="setting-item">
            <label>难度级别</label>
            <el-select
              v-model="localWeek.difficultyLevel"
              placeholder="选择难度级别"
              @change="emitUpdate"
            >
              <el-option label="入门" value="beginner" />
              <el-option label="初级" value="elementary" />
              <el-option label="中级" value="intermediate" />
              <el-option label="高级" value="advanced" />
              <el-option label="专家" value="expert" />
            </el-select>
          </div>
        </div>
      </div>

      <!-- General Materials -->
      <div class="section">
        <div class="section-header">
          <h4>通用课程资料</h4>
          <div class="section-description">
            <el-tag type="info" size="small">匿名可下载</el-tag>
          </div>
          <el-button type="text" size="small" @click="addGeneralMaterial">
            <el-icon><Plus /></el-icon>
            添加资料
          </el-button>
        </div>
        <div class="list-editor">
          <div
            v-for="(material, index) in localWeek.generalMaterials"
            :key="index"
            class="list-item"
          >
            <div class="material-inputs">
              <el-input
                v-model="localWeek.generalMaterials[index].title"
                placeholder="资料名称"
                @change="emitUpdate"
              />
              <el-select
                v-model="localWeek.generalMaterials[index].type"
                placeholder="资料类型"
                style="width: 120px"
                @change="emitUpdate"
              >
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
            </div>
            <el-button
              type="danger"
              text
              size="small"
              @click="removeGeneralMaterial(index)"
            >
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
        </div>
      </div>

      <!-- Targeted Materials -->
      <div class="section">
        <div class="section-header">
          <h4>针对性课程资料</h4>
          <div class="section-description">
            <el-tag type="warning" size="small">需要登录</el-tag>
          </div>
          <el-button type="text" size="small" @click="addTargetedMaterial">
            <el-icon><Plus /></el-icon>
            添加资料
          </el-button>
        </div>
        <div class="list-editor">
          <div
            v-for="(material, index) in localWeek.targetedMaterials"
            :key="index"
            class="list-item"
          >
            <div class="material-inputs">
              <el-input
                v-model="localWeek.targetedMaterials[index].title"
                placeholder="资料名称"
                @change="emitUpdate"
              />
              <el-select
                v-model="localWeek.targetedMaterials[index].type"
                placeholder="资料类型"
                style="width: 120px"
                @change="emitUpdate"
              >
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
            </div>
            <el-button
              type="danger"
              text
              size="small"
              @click="removeTargetedMaterial(index)"
            >
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
        </div>
      </div>

      <!-- Assignments -->
      <div class="section">
        <div class="section-header">
          <h4>作业要求</h4>
          <div class="section-description">
            <el-tag type="info" size="small">匿名可查看</el-tag>
          </div>
          <el-button type="text" size="small" @click="addAssignment">
            <el-icon><Plus /></el-icon>
            添加作业
          </el-button>
        </div>
        <div class="list-editor">
          <div
            v-for="(assignment, index) in localWeek.assignments"
            :key="index"
            class="list-item"
          >
            <el-input
              v-model="localWeek.assignments[index]"
              placeholder="输入作业要求"
              @change="emitUpdate"
            />
            <el-button
              type="danger"
              text
              size="small"
              @click="removeAssignment(index)"
            >
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { Plus, Delete } from '@element-plus/icons-vue'

const props = defineProps<{
  week: any
}>()

const emit = defineEmits<{
  update: [week: any]
}>()

const localWeek = ref({ ...props.week })

// Watch for changes and emit updates
watch(
  localWeek,
  (newWeek) => {
    emit('update', newWeek)
  },
  { deep: true }
)

// Methods for adding/removing items
const addObjective = () => {
  localWeek.value.objectives.push('')
}

const removeObjective = (index: number) => {
  localWeek.value.objectives.splice(index, 1)
}

const addKeyConcept = () => {
  localWeek.value.keyConcepts.push('')
}

const removeKeyConcept = (index: number) => {
  localWeek.value.keyConcepts.splice(index, 1)
}

const addPrerequisite = () => {
  localWeek.value.prerequisites.push('')
}

const removePrerequisite = (index: number) => {
  localWeek.value.prerequisites.splice(index, 1)
}

const addGeneralMaterial = () => {
  localWeek.value.generalMaterials.push({ title: '', type: 'other' })
}

const removeGeneralMaterial = (index: number) => {
  localWeek.value.generalMaterials.splice(index, 1)
}

const addTargetedMaterial = () => {
  localWeek.value.targetedMaterials.push({ title: '', type: 'other' })
}

const removeTargetedMaterial = (index: number) => {
  localWeek.value.targetedMaterials.splice(index, 1)
}

const addAssignment = () => {
  localWeek.value.assignments.push('')
}

const removeAssignment = (index: number) => {
  localWeek.value.assignments.splice(index, 1)
}

const emitUpdate = () => {
  emit('update', localWeek.value)
}
</script>

<style scoped>
.week-editor {
  background: white;
  border-radius: 8px;
  border: 1px solid #e1e8ed;
  overflow: hidden;
}

.week-header {
  background: #f8f9fa;
  padding: 16px 20px;
  border-bottom: 1px solid #e1e8ed;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.week-title {
  display: flex;
  align-items: center;
  gap: 16px;
  flex: 1;
}

.week-title h3 {
  margin: 0;
  font-size: 1.2rem;
  color: #2c3e50;
  min-width: 80px;
}

.topic-input {
  flex: 1;
}

.week-content {
  padding: 20px;
}

.section {
  margin-bottom: 24px;
}

.section:last-child {
  margin-bottom: 0;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.section-header h4 {
  margin: 0;
  font-size: 1rem;
  color: #2c3e50;
  font-weight: 600;
}

.section-description {
  flex: 1;
}

.list-editor {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.list-item {
  display: flex;
  gap: 8px;
  align-items: center;
}

.list-item .el-input {
  flex: 1;
}

.material-inputs {
  display: flex;
  gap: 8px;
  flex: 1;
}

.material-inputs .el-input {
  flex: 1;
}

.material-inputs .el-select {
  width: 120px;
}

.study-settings {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.setting-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 200px;
}

.setting-item label {
  font-size: 14px;
  color: #606266;
  font-weight: 500;
}

@media (max-width: 768px) {
  .week-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .week-title {
    width: 100%;
  }

  .section-header {
    flex-wrap: wrap;
  }

  .list-item {
    flex-direction: column;
    align-items: stretch;
  }

  .list-item .el-button {
    align-self: flex-end;
  }
}
</style>