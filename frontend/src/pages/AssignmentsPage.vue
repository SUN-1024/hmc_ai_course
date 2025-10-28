<template>
  <div class="assignments-page">
    <div class="page-header">
      <h1 class="page-title">作业提交</h1>
      <p class="page-subtitle">查看和提交课程作业</p>
    </div>

    <div class="assignments-container">
      <div class="assignment-list">
        <div class="assignment-card" v-for="week in assignments" :key="week.week">
          <div class="assignment-header">
            <div class="week-info">
              <h3 class="week-title">第{{ week.week }}周</h3>
              <p class="week-name">{{ week.name }}</p>
            </div>
            <div class="assignment-status" :class="week.status">
              {{ week.status === 'completed' ? '已完成' : week.status === 'pending' ? '待提交' : '未开始' }}
            </div>
          </div>
          <div class="assignment-content">
            <p class="assignment-description">{{ week.description }}</p>
            <div class="assignment-meta">
              <span class="due-date">截止时间: {{ week.dueDate }}</span>
              <span class="points">分值: {{ week.points }}</span>
            </div>
          </div>
          <div class="assignment-actions">
            <el-button
              type="primary"
              :disabled="week.status === 'not-started'"
              @click="goToAssignment(week.week)"
            >
              {{ week.status === 'completed' ? '查看提交' : '提交作业' }}
            </el-button>
            <el-button v-if="week.materials.length > 0" @click="downloadMaterials(week.materials)">
              下载资料
            </el-button>
          </div>
        </div>
      </div>

      <div class="assignments-sidebar">
        <div class="sidebar-card">
          <h3 class="sidebar-title">作业统计</h3>
          <div class="stats-grid">
            <div class="stat-item">
              <div class="stat-value">{{ completedAssignments }}</div>
              <div class="stat-label">已完成</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ pendingAssignments }}</div>
              <div class="stat-label">待提交</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ totalPoints }}</div>
              <div class="stat-label">总分值</div>
            </div>
          </div>
        </div>

        <div class="sidebar-card">
          <h3 class="sidebar-title">重要提醒</h3>
          <ul class="reminder-list">
            <li>作业提交截止时间为每周日 23:59</li>
            <li>每个作业有3次提交机会</li>
            <li>文件大小限制为1MB</li>
            <li>支持Python、Jupyter Notebook等格式</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

// Mock data for assignments
const assignments = ref([
  {
    week: 1,
    name: '我的人工智能第一堂课',
    description: '完成基础Python编程练习，了解AI在医学中的应用',
    status: 'completed',
    dueDate: '2025-03-10',
    points: 10,
    materials: ['lecture1.pdf', 'exercise1.py']
  },
  {
    week: 2,
    name: '医学人工智能实践初体验',
    description: '数据预处理和可视化练习，使用Pandas和Matplotlib',
    status: 'pending',
    dueDate: '2025-03-17',
    points: 15,
    materials: ['lecture2.pdf', 'dataset.csv']
  },
  {
    week: 3,
    name: '医学人工智能与数据分析',
    description: '数据清洗和特征工程练习',
    status: 'not-started',
    dueDate: '2025-03-24',
    points: 20,
    materials: ['lecture3.pdf']
  },
  {
    week: 4,
    name: '机器学习实战（一）',
    description: '监督学习算法实现',
    status: 'not-started',
    dueDate: '2025-03-31',
    points: 25,
    materials: []
  },
  {
    week: 5,
    name: '机器学习实战（二）',
    description: '决策树和模型评估',
    status: 'not-started',
    dueDate: '2025-04-07',
    points: 25,
    materials: []
  },
  {
    week: 6,
    name: '有监督式学习理论与实战',
    description: 'SVM和朴素贝叶斯算法',
    status: 'not-started',
    dueDate: '2025-04-14',
    points: 30,
    materials: []
  }
])

const completedAssignments = computed(() =>
  assignments.value.filter(a => a.status === 'completed').length
)

const pendingAssignments = computed(() =>
  assignments.value.filter(a => a.status === 'pending').length
)

const totalPoints = computed(() =>
  assignments.value.reduce((sum, a) => sum + a.points, 0)
)

function goToAssignment(week: number) {
  router.push(`/assignments/${week}`)
}

function downloadMaterials(materials: string[]) {
  // Mock download functionality
  console.log('Downloading materials:', materials)
  // In real implementation, this would trigger actual file downloads
}
</script>

<style scoped>
.assignments-page {
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-title {
  font-size: 2.5rem;
  font-weight: 700;
  color: #2c5aa0;
  margin-bottom: 8px;
}

.page-subtitle {
  font-size: 1.1rem;
  color: #6c757d;
}

.assignments-container {
  display: grid;
  grid-template-columns: 1fr 300px;
  gap: 32px;
}

.assignment-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.assignment-card {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  border: 1px solid #e9ecef;
  transition: all 0.3s ease;
}

.assignment-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.assignment-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.week-info h3 {
  margin: 0 0 4px 0;
  color: #2c5aa0;
  font-size: 1.3rem;
}

.week-name {
  margin: 0;
  color: #495057;
  font-weight: 500;
}

.assignment-status {
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 600;
}

.assignment-status.completed {
  background: #d4edda;
  color: #155724;
}

.assignment-status.pending {
  background: #fff3cd;
  color: #856404;
}

.assignment-status.not-started {
  background: #f8d7da;
  color: #721c24;
}

.assignment-content {
  margin-bottom: 20px;
}

.assignment-description {
  color: #6c757d;
  margin-bottom: 12px;
  line-height: 1.5;
}

.assignment-meta {
  display: flex;
  gap: 20px;
  font-size: 0.9rem;
  color: #6c757d;
}

.due-date {
  color: #dc3545;
  font-weight: 500;
}

.points {
  color: #28a745;
  font-weight: 500;
}

.assignment-actions {
  display: flex;
  gap: 12px;
}

.assignments-sidebar {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.sidebar-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  border: 1px solid #e9ecef;
}

.sidebar-title {
  margin: 0 0 16px 0;
  color: #2c5aa0;
  font-size: 1.2rem;
  font-weight: 600;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.stat-item {
  text-align: center;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #2c5aa0;
}

.stat-label {
  font-size: 0.8rem;
  color: #6c757d;
  margin-top: 4px;
}

.reminder-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.reminder-list li {
  padding: 8px 0;
  color: #6c757d;
  border-bottom: 1px solid #e9ecef;
}

.reminder-list li:last-child {
  border-bottom: none;
}

/* Responsive Design */
@media (max-width: 768px) {
  .assignments-container {
    grid-template-columns: 1fr;
  }

  .page-title {
    font-size: 2rem;
  }

  .assignment-header {
    flex-direction: column;
    gap: 12px;
  }

  .assignment-meta {
    flex-direction: column;
    gap: 8px;
  }

  .assignment-actions {
    flex-direction: column;
  }
}
</style>