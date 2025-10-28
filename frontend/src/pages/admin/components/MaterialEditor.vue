<template>
  <div class="material-editor">
    <div class="material-header">
      <h3>课程资料管理</h3>
      <el-button type="primary" @click="addMaterial">
        <el-icon><Plus /></el-icon>
        添加资料
      </el-button>
    </div>

    <div class="materials-list">
      <div
        v-for="(material, index) in localMaterials"
        :key="index"
        class="material-item"
      >
        <div class="material-content">
          <div class="material-info">
            <div class="material-title">
              <el-input
                v-model="material.title"
                placeholder="资料标题"
                @change="emitUpdate"
              />
            </div>
            <div class="material-meta">
              <el-select
                v-model="material.material_type"
                placeholder="选择资料类型"
                @change="emitUpdate"
              >
                <el-option label="幻灯片" value="slides" />
                <el-option label="讲义" value="lecture_notes" />
                <el-option label="阅读材料" value="reading" />
                <el-option label="练习题" value="exercise" />
                <el-option label="参考答案" value="solution" />
                <el-option label="代码文件" value="code" />
                <el-option label="数据集" value="data" />
                <el-option label="视频" value="video" />
                <el-option label="音频" value="audio" />
                <el-option label="其他" value="other" />
              </el-select>

              <el-switch
                v-model="material.is_public"
                active-text="公开"
                inactive-text="私有"
                @change="emitUpdate"
              />

              <el-input
                v-if="material.material_type === 'video' || material.material_type === 'audio'"
                v-model="material.duration_minutes"
                type="number"
                :min="0"
                placeholder="时长(分钟)"
                @change="emitUpdate"
                style="width: 120px;"
              />
            </div>

            <div class="material-description">
              <el-input
                v-model="material.description_md"
                type="textarea"
                :rows="2"
                placeholder="资料描述 (支持Markdown)"
                @change="emitUpdate"
              />
            </div>

            <div class="material-url">
              <el-input
                v-model="material.link_url"
                placeholder="资料链接 (可选)"
                @change="emitUpdate"
              />
            </div>
          </div>

          <div class="material-actions">
            <el-button
              type="danger"
              text
              @click="removeMaterial(index)"
            >
              <el-icon><Delete /></el-icon>
              删除
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="localMaterials.length === 0" class="empty-state">
      <el-empty description="暂无课程资料" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { Plus, Delete } from '@element-plus/icons-vue'

const props = defineProps<{
  materials: any[]
}>()

const emit = defineEmits<{
  update: [materials: any[]]
}>()

const localMaterials = ref([...props.materials])

// Watch for changes and emit updates
watch(
  localMaterials,
  (newMaterials) => {
    emit('update', newMaterials)
  },
  { deep: true }
)

// Methods
const addMaterial = () => {
  localMaterials.value.push({
    title: '',
    material_type: 'other',
    description_md: '',
    link_url: '',
    is_public: true,
    duration_minutes: null
  })
}

const removeMaterial = (index: number) => {
  localMaterials.value.splice(index, 1)
}

const emitUpdate = () => {
  emit('update', localMaterials.value)
}
</script>

<style scoped>
.material-editor {
  background: white;
  border-radius: 8px;
  border: 1px solid #e1e8ed;
  overflow: hidden;
}

.material-header {
  background: #f8f9fa;
  padding: 16px 20px;
  border-bottom: 1px solid #e1e8ed;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.material-header h3 {
  margin: 0;
  font-size: 1.2rem;
  color: #2c3e50;
}

.materials-list {
  padding: 20px;
}

.material-item {
  border: 1px solid #e1e8ed;
  border-radius: 6px;
  margin-bottom: 16px;
  background: #fafbfc;
}

.material-item:last-child {
  margin-bottom: 0;
}

.material-content {
  padding: 16px;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
}

.material-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.material-title {
  flex: 1;
}

.material-meta {
  display: flex;
  gap: 12px;
  align-items: center;
  flex-wrap: wrap;
}

.material-description {
  flex: 1;
}

.material-url {
  flex: 1;
}

.material-actions {
  display: flex;
  align-items: flex-start;
}

.empty-state {
  padding: 40px 20px;
  text-align: center;
}

@media (max-width: 768px) {
  .material-content {
    flex-direction: column;
    align-items: stretch;
  }

  .material-meta {
    flex-direction: column;
    align-items: stretch;
  }

  .material-actions {
    align-self: flex-end;
  }
}
</style>