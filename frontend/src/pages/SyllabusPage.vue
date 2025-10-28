<template>
  <div class="syllabus-page">
    <!-- Hero Section -->
    <div class="hero-section">
      <div class="hero-content">
        <h1 class="page-title">课程大纲</h1>
        <p class="page-subtitle">医学人工智能实践 - 16周完整课程安排</p>
        <p class="page-description">
          本课程采用渐进式教学法，从基础概念到高级应用，帮助学生全面掌握人工智能在医学领域的应用
        </p>
      </div>
    </div>

    <!-- Syllabus Timeline -->
    <div class="syllabus-container">
      <div class="timeline">
        <!-- Phase 1: Foundation -->
        <div class="phase-section">
          <div class="phase-header">
            <h2 class="phase-title">第一阶段：基础入门</h2>
            <div class="phase-meta">第1-4周</div>
          </div>
          <div class="week-cards">
            <div
              v-for="week in foundationWeeks"
              :key="week.number"
              class="week-card"
              :class="{ 'current-week': week.isCurrent }"
            >
              <div class="week-header">
                <div class="week-number">第{{ week.number }}周</div>
                <div class="week-status" v-if="week.status">{{ week.status }}</div>
              </div>
              <h3 class="week-topic">{{ week.topic }}</h3>
              <div class="week-content">
                <div class="learning-objectives">
                  <h4>学习目标</h4>
                  <ul>
                    <li v-for="objective in week.objectives" :key="objective">{{ objective }}</li>
                  </ul>
                </div>
                <!-- 通用课程资料 - 匿名可访问 -->
                <div class="materials general-materials">
                  <h4>通用课程资料</h4>
                  <div class="materials-description">
                    <el-tag type="info" size="small">匿名可下载</el-tag>
                  </div>
                  <ul>
                    <li v-for="material in week.generalMaterials" :key="material">
                      {{ material }}
                      <el-button
                        type="text"
                        size="small"
                        @click="downloadGeneralMaterial(week.number, material)"
                        class="download-btn"
                      >
                        下载
                      </el-button>
                    </li>
                  </ul>
                </div>

                <!-- 针对性课程资料 - 需要登录 -->
                <div class="materials targeted-materials">
                  <h4>针对性课程资料</h4>
                  <div class="materials-description">
                    <el-tag type="warning" size="small" v-if="!isAuthenticated">需要登录</el-tag>
                    <el-tag type="success" size="small" v-else-if="isTeacher">教师可上传</el-tag>
                    <el-tag type="info" size="small" v-else>学生可下载</el-tag>
                  </div>
                  <ul>
                    <li v-for="material in week.targetedMaterials" :key="material">
                      {{ material }}
                      <div class="material-actions">
                        <el-button
                          type="text"
                          size="small"
                          @click="downloadTargetedMaterial(week.number, material)"
                          :disabled="!isAuthenticated"
                          class="download-btn"
                        >
                          下载
                        </el-button>
                        <el-button
                          type="text"
                          size="small"
                          @click="uploadTargetedMaterial(week.number)"
                          v-if="isTeacher && isAuthenticated"
                          class="upload-btn"
                        >
                          上传
                        </el-button>
                      </div>
                    </li>
                  </ul>
                  <!-- 空状态提示 -->
                  <div v-if="week.targetedMaterials.length === 0" class="empty-materials">
                    <p v-if="!isAuthenticated">请登录后查看针对性资料</p>
                    <p v-else-if="isTeacher">暂无针对性资料，点击上传添加</p>
                    <p v-else>暂无针对性资料</p>
                  </div>
                </div>
                <div class="assignments" v-if="week.assignments">
                  <h4>作业要求</h4>
                  <ul>
                    <li v-for="assignment in week.assignments" :key="assignment">{{ assignment }}</li>
                  </ul>
                </div>
              </div>
              <div class="week-actions">
                <el-button type="primary" size="small" @click="viewWeekDetails(week)">
                  查看详情
                </el-button>
                <el-button size="small" @click="downloadMaterials(week)">
                  下载资料
                </el-button>
              </div>
            </div>
          </div>
        </div>

        <!-- Phase 2: Core Concepts -->
        <div class="phase-section">
          <div class="phase-header">
            <h2 class="phase-title">第二阶段：核心概念</h2>
            <div class="phase-meta">第5-8周</div>
          </div>
          <div class="week-cards">
            <div
              v-for="week in coreWeeks"
              :key="week.number"
              class="week-card"
              :class="{ 'current-week': week.isCurrent }"
            >
              <div class="week-header">
                <div class="week-number">第{{ week.number }}周</div>
                <div class="week-status" v-if="week.status">{{ week.status }}</div>
              </div>
              <h3 class="week-topic">{{ week.topic }}</h3>
              <div class="week-content">
                <div class="learning-objectives">
                  <h4>学习目标</h4>
                  <ul>
                    <li v-for="objective in week.objectives" :key="objective">{{ objective }}</li>
                  </ul>
                </div>
                <!-- 通用课程资料 - 匿名可访问 -->
                <div class="materials general-materials">
                  <h4>通用课程资料</h4>
                  <div class="materials-description">
                    <el-tag type="info" size="small">匿名可下载</el-tag>
                  </div>
                  <ul>
                    <li v-for="material in week.generalMaterials" :key="material">
                      {{ material }}
                      <el-button
                        type="text"
                        size="small"
                        @click="downloadGeneralMaterial(week.number, material)"
                        class="download-btn"
                      >
                        下载
                      </el-button>
                    </li>
                  </ul>
                </div>

                <!-- 针对性课程资料 - 需要登录 -->
                <div class="materials targeted-materials">
                  <h4>针对性课程资料</h4>
                  <div class="materials-description">
                    <el-tag type="warning" size="small" v-if="!isAuthenticated">需要登录</el-tag>
                    <el-tag type="success" size="small" v-else-if="isTeacher">教师可上传</el-tag>
                    <el-tag type="info" size="small" v-else>学生可下载</el-tag>
                  </div>
                  <ul>
                    <li v-for="material in week.targetedMaterials" :key="material">
                      {{ material }}
                      <div class="material-actions">
                        <el-button
                          type="text"
                          size="small"
                          @click="downloadTargetedMaterial(week.number, material)"
                          :disabled="!isAuthenticated"
                          class="download-btn"
                        >
                          下载
                        </el-button>
                        <el-button
                          type="text"
                          size="small"
                          @click="uploadTargetedMaterial(week.number)"
                          v-if="isTeacher && isAuthenticated"
                          class="upload-btn"
                        >
                          上传
                        </el-button>
                      </div>
                    </li>
                  </ul>
                  <!-- 空状态提示 -->
                  <div v-if="week.targetedMaterials.length === 0" class="empty-materials">
                    <p v-if="!isAuthenticated">请登录后查看针对性资料</p>
                    <p v-else-if="isTeacher">暂无针对性资料，点击上传添加</p>
                    <p v-else>暂无针对性资料</p>
                  </div>
                </div>
                <div class="assignments" v-if="week.assignments">
                  <h4>作业要求</h4>
                  <ul>
                    <li v-for="assignment in week.assignments" :key="assignment">{{ assignment }}</li>
                  </ul>
                </div>
              </div>
              <div class="week-actions">
                <el-button type="primary" size="small" @click="viewWeekDetails(week)">
                  查看详情
                </el-button>
                <el-button size="small" @click="downloadMaterials(week)">
                  下载资料
                </el-button>
              </div>
            </div>
          </div>
        </div>

        <!-- Phase 3: Applications -->
        <div class="phase-section">
          <div class="phase-header">
            <h2 class="phase-title">第三阶段：应用实践</h2>
            <div class="phase-meta">第9-12周</div>
          </div>
          <div class="week-cards">
            <div
              v-for="week in applicationWeeks"
              :key="week.number"
              class="week-card"
              :class="{ 'current-week': week.isCurrent }"
            >
              <div class="week-header">
                <div class="week-number">第{{ week.number }}周</div>
                <div class="week-status" v-if="week.status">{{ week.status }}</div>
              </div>
              <h3 class="week-topic">{{ week.topic }}</h3>
              <div class="week-content">
                <div class="learning-objectives">
                  <h4>学习目标</h4>
                  <ul>
                    <li v-for="objective in week.objectives" :key="objective">{{ objective }}</li>
                  </ul>
                </div>
                <!-- 通用课程资料 - 匿名可访问 -->
                <div class="materials general-materials">
                  <h4>通用课程资料</h4>
                  <div class="materials-description">
                    <el-tag type="info" size="small">匿名可下载</el-tag>
                  </div>
                  <ul>
                    <li v-for="material in week.generalMaterials" :key="material">
                      {{ material }}
                      <el-button
                        type="text"
                        size="small"
                        @click="downloadGeneralMaterial(week.number, material)"
                        class="download-btn"
                      >
                        下载
                      </el-button>
                    </li>
                  </ul>
                </div>

                <!-- 针对性课程资料 - 需要登录 -->
                <div class="materials targeted-materials">
                  <h4>针对性课程资料</h4>
                  <div class="materials-description">
                    <el-tag type="warning" size="small" v-if="!isAuthenticated">需要登录</el-tag>
                    <el-tag type="success" size="small" v-else-if="isTeacher">教师可上传</el-tag>
                    <el-tag type="info" size="small" v-else>学生可下载</el-tag>
                  </div>
                  <ul>
                    <li v-for="material in week.targetedMaterials" :key="material">
                      {{ material }}
                      <div class="material-actions">
                        <el-button
                          type="text"
                          size="small"
                          @click="downloadTargetedMaterial(week.number, material)"
                          :disabled="!isAuthenticated"
                          class="download-btn"
                        >
                          下载
                        </el-button>
                        <el-button
                          type="text"
                          size="small"
                          @click="uploadTargetedMaterial(week.number)"
                          v-if="isTeacher && isAuthenticated"
                          class="upload-btn"
                        >
                          上传
                        </el-button>
                      </div>
                    </li>
                  </ul>
                  <!-- 空状态提示 -->
                  <div v-if="week.targetedMaterials.length === 0" class="empty-materials">
                    <p v-if="!isAuthenticated">请登录后查看针对性资料</p>
                    <p v-else-if="isTeacher">暂无针对性资料，点击上传添加</p>
                    <p v-else>暂无针对性资料</p>
                  </div>
                </div>
                <div class="assignments" v-if="week.assignments">
                  <h4>作业要求</h4>
                  <ul>
                    <li v-for="assignment in week.assignments" :key="assignment">{{ assignment }}</li>
                  </ul>
                </div>
              </div>
              <div class="week-actions">
                <el-button type="primary" size="small" @click="viewWeekDetails(week)">
                  查看详情
                </el-button>
                <el-button size="small" @click="downloadMaterials(week)">
                  下载资料
                </el-button>
              </div>
            </div>
          </div>
        </div>

        <!-- Phase 4: Integration -->
        <div class="phase-section">
          <div class="phase-header">
            <h2 class="phase-title">第四阶段：综合应用</h2>
            <div class="phase-meta">第13-16周</div>
          </div>
          <div class="week-cards">
            <div
              v-for="week in integrationWeeks"
              :key="week.number"
              class="week-card"
              :class="{ 'current-week': week.isCurrent }"
            >
              <div class="week-header">
                <div class="week-number">第{{ week.number }}周</div>
                <div class="week-status" v-if="week.status">{{ week.status }}</div>
              </div>
              <h3 class="week-topic">{{ week.topic }}</h3>
              <div class="week-content">
                <div class="learning-objectives">
                  <h4>学习目标</h4>
                  <ul>
                    <li v-for="objective in week.objectives" :key="objective">{{ objective }}</li>
                  </ul>
                </div>
                <!-- 通用课程资料 - 匿名可访问 -->
                <div class="materials general-materials">
                  <h4>通用课程资料</h4>
                  <div class="materials-description">
                    <el-tag type="info" size="small">匿名可下载</el-tag>
                  </div>
                  <ul>
                    <li v-for="material in week.generalMaterials" :key="material">
                      {{ material }}
                      <el-button
                        type="text"
                        size="small"
                        @click="downloadGeneralMaterial(week.number, material)"
                        class="download-btn"
                      >
                        下载
                      </el-button>
                    </li>
                  </ul>
                </div>

                <!-- 针对性课程资料 - 需要登录 -->
                <div class="materials targeted-materials">
                  <h4>针对性课程资料</h4>
                  <div class="materials-description">
                    <el-tag type="warning" size="small" v-if="!isAuthenticated">需要登录</el-tag>
                    <el-tag type="success" size="small" v-else-if="isTeacher">教师可上传</el-tag>
                    <el-tag type="info" size="small" v-else>学生可下载</el-tag>
                  </div>
                  <ul>
                    <li v-for="material in week.targetedMaterials" :key="material">
                      {{ material }}
                      <div class="material-actions">
                        <el-button
                          type="text"
                          size="small"
                          @click="downloadTargetedMaterial(week.number, material)"
                          :disabled="!isAuthenticated"
                          class="download-btn"
                        >
                          下载
                        </el-button>
                        <el-button
                          type="text"
                          size="small"
                          @click="uploadTargetedMaterial(week.number)"
                          v-if="isTeacher && isAuthenticated"
                          class="upload-btn"
                        >
                          上传
                        </el-button>
                      </div>
                    </li>
                  </ul>
                  <!-- 空状态提示 -->
                  <div v-if="week.targetedMaterials.length === 0" class="empty-materials">
                    <p v-if="!isAuthenticated">请登录后查看针对性资料</p>
                    <p v-else-if="isTeacher">暂无针对性资料，点击上传添加</p>
                    <p v-else>暂无针对性资料</p>
                  </div>
                </div>
                <div class="assignments" v-if="week.assignments">
                  <h4>作业要求</h4>
                  <ul>
                    <li v-for="assignment in week.assignments" :key="assignment">{{ assignment }}</li>
                  </ul>
                </div>
              </div>
              <div class="week-actions">
                <el-button type="primary" size="small" @click="viewWeekDetails(week)">
                  查看详情
                </el-button>
                <el-button size="small" @click="downloadMaterials(week)">
                  下载资料
                </el-button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Course Progress -->
    <div class="progress-section">
      <div class="container">
        <h2 class="section-title">课程进度概览</h2>
        <div class="progress-grid">
          <div class="progress-card">
            <div class="progress-icon">📚</div>
            <h3>已完成</h3>
            <div class="progress-count">{{ completedWeeks }}</div>
            <div class="progress-label">周次</div>
          </div>
          <div class="progress-card">
            <div class="progress-icon">🔄</div>
            <h3>进行中</h3>
            <div class="progress-count">{{ currentWeeks }}</div>
            <div class="progress-label">周次</div>
          </div>
          <div class="progress-card">
            <div class="progress-icon">⏳</div>
            <h3>待开始</h3>
            <div class="progress-count">{{ upcomingWeeks }}</div>
            <div class="progress-label">周次</div>
          </div>
          <div class="progress-card">
            <div class="progress-icon">🎯</div>
            <h3>总周数</h3>
            <div class="progress-count">{{ totalWeeks }}</div>
            <div class="progress-label">周次</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

// 计算认证状态和角色
const isAuthenticated = computed(() => authStore.isAuthenticated)
const isTeacher = computed(() => authStore.role === 'teacher' || authStore.role === 'admin')

// 完整的16周课程数据
const allWeeks = [
  {
    number: 1,
    topic: '我的人工智能第一堂课',
    status: '已完成',
    isCurrent: false,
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
  {
    number: 2,
    topic: '医学人工智能实践初体验',
    status: '已完成',
    isCurrent: false,
    objectives: [
      '掌握Python基础编程技能',
      '了解医学数据处理的基本流程',
      '完成第一个医学AI小项目'
    ],
    generalMaterials: [
      'Python编程基础教程',
      '医学数据集示例',
      'Jupyter Notebook使用指南'
    ],
    targetedMaterials: [
      'Python进阶练习',
      '医学数据处理实战'
    ],
    assignments: [
      '完成Python基础编程练习',
      '分析简单的医学数据集'
    ]
  },
  {
    number: 3,
    topic: '医学人工智能与数据分析',
    status: '进行中',
    isCurrent: true,
    objectives: [
      '掌握数据预处理和特征工程',
      '理解医学数据的特殊性',
      '学习数据可视化技术'
    ],
    generalMaterials: [
      '数据预处理方法PPT',
      '特征工程实战指南',
      '医学数据可视化案例'
    ],
    targetedMaterials: [
      '高级数据清洗技巧',
      '特征选择方法'
    ],
    assignments: [
      '完成数据清洗和预处理任务',
      '创建数据可视化报告'
    ]
  },
  {
    number: 4,
    topic: '机器学习实战（一）',
    status: '待开始',
    isCurrent: false,
    objectives: [
      '理解机器学习的基本概念',
      '掌握监督学习算法原理',
      '实现简单的分类和回归模型'
    ],
    generalMaterials: [
      '机器学习基础理论',
      'scikit-learn使用教程',
      '医学分类问题案例'
    ],
    targetedMaterials: [
      '模型调优指南',
      '性能评估方法'
    ],
    assignments: [
      '实现KNN分类器',
      '完成线性回归模型'
    ]
  },
  {
    number: 5,
    topic: '机器学习实战（二）（课后阶段测试一）',
    status: '待开始',
    isCurrent: false,
    objectives: [
      '掌握决策树和随机森林',
      '理解模型评估方法',
      '完成第一阶段知识测试'
    ],
    generalMaterials: [
      '决策树算法详解',
      '模型评估指标',
      '阶段测试复习资料'
    ],
    targetedMaterials: [
      '决策树调优指南',
      '模型评估实战'
    ],
    assignments: [
      '实现决策树分类器',
      '完成阶段测试一'
    ]
  },
  {
    number: 6,
    topic: '有监督式学习理论与实战',
    status: '待开始',
    isCurrent: false,
    objectives: [
      '深入理解有监督学习',
      '掌握SVM和朴素贝叶斯',
      '应用有监督学习解决医学问题'
    ],
    generalMaterials: [
      'SVM算法原理',
      '朴素贝叶斯分类',
      '医学诊断案例'
    ],
    targetedMaterials: [
      'SVM参数调优',
      '医学诊断实战案例'
    ],
    assignments: [
      '实现SVM分类器',
      '完成医学诊断预测项目'
    ]
  },
  {
    number: 7,
    topic: '无监督式学习理论与实战',
    status: '待开始',
    isCurrent: false,
    objectives: [
      '理解无监督学习概念',
      '掌握聚类和降维技术',
      '应用无监督学习分析医学数据'
    ],
    generalMaterials: [
      'K-means聚类算法',
      'PCA降维技术',
      '患者分群分析案例'
    ],
    targetedMaterials: [
      '高级聚类算法',
      '降维实战案例'
    ],
    assignments: [
      '实现K-means聚类',
      '完成患者分群分析'
    ]
  },
  {
    number: 8,
    topic: '神经网络与深度学习理论与实战',
    status: '待开始',
    isCurrent: false,
    objectives: [
      '理解神经网络基本原理',
      '掌握深度学习框架',
      '构建简单的神经网络模型'
    ],
    generalMaterials: [
      '神经网络基础',
      'TensorFlow/PyTorch入门',
      '深度学习在医学中的应用'
    ],
    targetedMaterials: [
      '神经网络调优技巧',
      '深度学习实战项目'
    ],
    assignments: [
      '构建多层感知机',
      '完成手写数字识别'
    ]
  },
  {
    number: 9,
    topic: '医学自然语言处理小试牛刀',
    status: '待开始',
    isCurrent: false,
    objectives: [
      '了解自然语言处理基础',
      '掌握文本预处理技术',
      '应用NLP处理医学文本'
    ],
    generalMaterials: [
      'NLP基础概念',
      '文本预处理方法',
      '医学文献分析案例'
    ],
    targetedMaterials: [
      '高级NLP技术',
      '医学文本分析实战'
    ],
    assignments: [
      '完成文本预处理任务',
      '构建简单的文本分类器'
    ]
  },
  {
    number: 10,
    topic: '医学图像分析小试牛刀（课后阶段测试二）',
    status: '待开始',
    isCurrent: false,
    objectives: [
      '掌握医学图像处理基础',
      '理解卷积神经网络',
      '完成第二阶段知识测试'
    ],
    generalMaterials: [
      '医学图像处理技术',
      'CNN原理与应用',
      '阶段测试复习资料'
    ],
    targetedMaterials: [
      '医学图像分析实战',
      'CNN调优指南'
    ],
    assignments: [
      '实现简单的图像分类',
      '完成阶段测试二'
    ]
  },
  {
    number: 11,
    topic: '医学大模型实战（一）',
    status: '待开始',
    isCurrent: false,
    objectives: [
      '了解大模型基本概念',
      '掌握Transformer架构',
      '学习医学大模型应用'
    ],
    generalMaterials: [
      '大模型技术概述',
      'Transformer原理',
      '医学大模型案例'
    ],
    targetedMaterials: [
      '大模型架构详解',
      '医学大模型应用案例'
    ],
    assignments: [
      '分析大模型在医学中的应用',
      '完成相关文献阅读'
    ]
  },
  {
    number: 12,
    topic: '医学大模型实战（二）',
    status: '待开始',
    isCurrent: false,
    objectives: [
      '深入理解大模型微调',
      '掌握提示工程技巧',
      '应用大模型解决医学问题'
    ],
    generalMaterials: [
      '大模型微调方法',
      '提示工程指南',
      '医学问答系统案例'
    ],
    targetedMaterials: [
      '大模型微调实战',
      '高级提示工程技巧'
    ],
    assignments: [
      '设计医学问答提示',
      '完成大模型应用项目'
    ]
  },
  {
    number: 13,
    topic: '医学数据分析实战（一）',
    status: '待开始',
    isCurrent: false,
    objectives: [
      '掌握高级数据分析技术',
      '理解时间序列分析',
      '应用统计方法分析医学数据'
    ],
    generalMaterials: [
      '高级数据分析方法',
      '时间序列分析',
      '医学统计案例'
    ],
    targetedMaterials: [
      '高级统计方法',
      '时间序列实战'
    ],
    assignments: [
      '完成时间序列分析',
      '撰写数据分析报告'
    ]
  },
  {
    number: 14,
    topic: '医学数据分析实战（二）',
    status: '待开始',
    isCurrent: false,
    objectives: [
      '掌握多变量分析方法',
      '理解生存分析技术',
      '完成复杂医学数据分析'
    ],
    generalMaterials: [
      '多变量分析技术',
      '生存分析方法',
      '临床数据分析案例'
    ],
    targetedMaterials: [
      '多变量分析实战',
      '生存分析案例研究'
    ],
    assignments: [
      '完成多变量分析项目',
      '进行生存分析实践'
    ]
  },
  {
    number: 15,
    topic: '医工交叉案例分析',
    status: '待开始',
    isCurrent: false,
    objectives: [
      '理解医工交叉研究',
      '分析真实医学AI案例',
      '培养跨学科思维能力'
    ],
    generalMaterials: [
      '医工交叉研究案例',
      '医学AI成功项目',
      '跨学科合作指南'
    ],
    assignments: [
      '分析医工交叉案例',
      '提出创新性解决方案'
    ]
  },
  {
    number: 16,
    topic: '综合案例讨论与实践、课程实战考核',
    status: '待开始',
    isCurrent: false,
    objectives: [
      '综合运用所学知识',
      '完成课程最终项目',
      '展示学习成果'
    ],
    generalMaterials: [
      '综合项目指导',
      '考核要求说明',
      '优秀项目案例'
    ],
    assignments: [
      '完成综合实践项目',
      '准备课程考核展示'
    ]
  }
]

// 计算进度统计
const completedWeeks = computed(() => allWeeks.filter(week => week.status === '已完成').length)
const currentWeeks = computed(() => allWeeks.filter(week => week.status === '进行中').length)
const upcomingWeeks = computed(() => allWeeks.filter(week => week.status === '待开始').length)
const totalWeeks = computed(() => allWeeks.length)

// 按阶段分组
const foundationWeeks = computed(() => allWeeks.slice(0, 4))
const coreWeeks = computed(() => allWeeks.slice(4, 8))
const applicationWeeks = computed(() => allWeeks.slice(8, 12))
const integrationWeeks = computed(() => allWeeks.slice(12, 16))

// 方法
function viewWeekDetails(week: any) {
  ElMessage.info(`查看第${week.number}周详情：${week.topic}`)
  // 这里可以跳转到具体的周次详情页面
}

function downloadMaterials(week: any) {
  ElMessage.success(`开始下载第${week.number}周学习资料`)
  // 这里可以实现具体的下载逻辑
}

function downloadGeneralMaterial(weekNumber: number, material: string) {
  ElMessage.success(`下载第${weekNumber}周通用资料：${material}`)
  // 这里可以实现具体的下载逻辑
}

function downloadTargetedMaterial(weekNumber: number, material: string) {
  if (!isAuthenticated.value) {
    ElMessage.warning('请先登录后再下载针对性资料')
    return
  }
  ElMessage.success(`下载第${weekNumber}周针对性资料：${material}`)
  // 这里可以实现具体的下载逻辑
}

function uploadTargetedMaterial(weekNumber: number) {
  if (!isAuthenticated.value) {
    ElMessage.warning('请先登录后再上传资料')
    return
  }
  if (!isTeacher.value) {
    ElMessage.warning('只有教师可以上传针对性资料')
    return
  }
  ElMessage.info(`上传第${weekNumber}周针对性资料`)
  // 这里可以实现具体的上传逻辑
}
</script>

<style scoped>
.syllabus-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

/* Hero Section */
.hero-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 60px 0;
  text-align: center;
}

.hero-content {
  max-width: 800px;
  margin: 0 auto;
  padding: 0 20px;
}

.page-title {
  font-size: 3rem;
  font-weight: 700;
  margin-bottom: 1rem;
}

.page-subtitle {
  font-size: 1.5rem;
  font-weight: 300;
  margin-bottom: 1.5rem;
  opacity: 0.9;
}

.page-description {
  font-size: 1.1rem;
  line-height: 1.6;
  opacity: 0.95;
}

/* Syllabus Container */
.syllabus-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 60px 20px;
}

/* Phase Sections */
.phase-section {
  margin-bottom: 60px;
}

.phase-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding-bottom: 15px;
  border-bottom: 2px solid #e2e8f0;
}

.phase-title {
  font-size: 2rem;
  font-weight: 600;
  color: #2d3748;
}

.phase-meta {
  font-size: 1.1rem;
  color: #718096;
  font-weight: 500;
}

/* Week Cards Grid */
.week-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: 24px;
}

.week-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  border-left: 4px solid #667eea;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.week-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.week-card.current-week {
  border-left-color: #48bb78;
  background: linear-gradient(135deg, #f0fff4 0%, #ffffff 100%);
}

.week-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.week-number {
  font-size: 1.2rem;
  font-weight: 700;
  color: #667eea;
}

.week-status {
  font-size: 0.9rem;
  padding: 4px 12px;
  border-radius: 20px;
  background: #edf2f7;
  color: #4a5568;
  font-weight: 500;
}

.week-topic {
  font-size: 1.3rem;
  font-weight: 600;
  color: #2d3748;
  margin-bottom: 20px;
  line-height: 1.4;
}

.week-content {
  margin-bottom: 20px;
}

.learning-objectives,
.materials,
.assignments {
  margin-bottom: 16px;
}

.learning-objectives h4,
.materials h4,
.assignments h4 {
  font-size: 1rem;
  font-weight: 600;
  color: #4a5568;
  margin-bottom: 8px;
}

.learning-objectives ul,
.materials ul,
.assignments ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.learning-objectives li,
.materials li,
.assignments li {
  padding: 4px 0;
  font-size: 0.9rem;
  color: #718096;
  line-height: 1.4;
}

.learning-objectives li::before,
.materials li::before,
.assignments li::before {
  content: "•";
  color: #667eea;
  font-weight: bold;
  display: inline-block;
  width: 1em;
  margin-left: -1em;
}

.week-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

/* Progress Section */
.progress-section {
  background: white;
  padding: 60px 0;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.section-title {
  font-size: 2.5rem;
  text-align: center;
  margin-bottom: 3rem;
  color: #2d3748;
  font-weight: 600;
}

.progress-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 2rem;
}

.progress-card {
  text-align: center;
  padding: 2rem;
  background: #f8f9fa;
  border-radius: 12px;
  transition: transform 0.3s ease;
}

.progress-card:hover {
  transform: translateY(-5px);
}

.progress-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.progress-card h3 {
  font-size: 1.2rem;
  margin-bottom: 0.5rem;
  color: #2d3748;
}

.progress-count {
  font-size: 2rem;
  font-weight: 700;
  color: #667eea;
  margin-bottom: 0.5rem;
}

.progress-label {
  color: #718096;
  font-size: 0.9rem;
}

/* Responsive Design */
@media (max-width: 768px) {
  .page-title {
    font-size: 2.2rem;
  }

  .page-subtitle {
    font-size: 1.2rem;
  }

  .phase-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }

  .week-cards {
    grid-template-columns: 1fr;
  }

  .week-actions {
    justify-content: center;
  }

  .progress-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 480px) {
  .progress-grid {
    grid-template-columns: 1fr;
  }
}
</style>