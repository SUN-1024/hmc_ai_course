<template>
  <div class="course-introduction">
    <!-- Hero Section -->
    <div class="hero-section">
      <div class="hero-content">
        <h1 class="course-title">医学人工智能实践</h1>
        <h2 class="course-subtitle">Medical AI Practice</h2>
        <p class="course-description">
          本课程旨在为医学专业学生提供人工智能技术在医疗领域应用的实践性学习体验，
          结合理论知识与实际案例分析，培养学生在医学人工智能领域的专业技能。
        </p>
        <div class="course-meta">
          <div class="meta-item">
            <span class="meta-label">课程代码</span>
            <span class="meta-value">MED-AI-2024</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">学分</span>
            <span class="meta-value">3</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">学时</span>
            <span class="meta-value">48</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Course Information Section -->
    <div class="info-section">
      <div class="container">
        <div class="info-grid">
          <div class="info-card">
            <h3 class="info-title">课程目标</h3>
            <ul class="info-list">
              <li>掌握人工智能在医学领域的基本概念和应用</li>
              <li>学习机器学习算法在医学数据分析中的应用</li>
              <li>理解深度学习在医学图像和自然语言处理中的作用</li>
              <li>培养解决实际医学问题的AI技术应用能力</li>
              <li>了解医学大模型的发展现状和未来趋势</li>
            </ul>
          </div>

          <div class="info-card">
            <h3 class="info-title">先修要求</h3>
            <ul class="info-list">
              <li>基础医学知识</li>
              <li>Python编程基础</li>
              <li>统计学基础</li>
              <li>线性代数基础</li>
            </ul>
          </div>

          <div class="info-card">
            <h3 class="info-title">教学团队</h3>
            <div class="team-info">
              <div class="instructor">
                <strong>主讲教师</strong>
                <p>孙冠群 副教授</p>
                <p class="contact-info">邮箱：sun.guanqun@hmc.edu.cn</p>
              </div>
              <div class="affiliation">
                <strong>单位</strong>
                <p>杭州医学院</p>
                <p>信息工程学院实验教学中心</p>
              </div>
            </div>
          </div>

          <div class="info-card">
            <h3 class="info-title">课程特色</h3>
            <ul class="info-list">
              <li>理论与实践相结合的教学模式</li>
              <li>真实的医学数据集和案例分析</li>
              <li>前沿的AI技术在医学领域的应用</li>
              <li>小组合作与个人项目并重</li>
              <li>行业专家讲座和workshop</li>
            </ul>
          </div>
        </div>
      </div>
    </div>

    <!-- Syllabus Overview -->
    <div class="syllabus-section">
      <div class="container">
        <h2 class="section-title">课程大纲概览</h2>
        <div class="syllabus-grid">
          <div class="syllabus-phase">
            <h3 class="phase-title">基础阶段 (第1-4周)</h3>
            <div class="week-items">
              <div class="week-item" v-for="week in foundationWeeks" :key="week.number">
                <span class="week-number">第{{ week.number }}周</span>
                <span class="week-topic">{{ week.topic }}</span>
              </div>
            </div>
          </div>

          <div class="syllabus-phase">
            <h3 class="phase-title">核心阶段 (第5-8周)</h3>
            <div class="week-items">
              <div class="week-item" v-for="week in coreWeeks" :key="week.number">
                <span class="week-number">第{{ week.number }}周</span>
                <span class="week-topic">{{ week.topic }}</span>
              </div>
            </div>
          </div>

          <div class="syllabus-phase">
            <h3 class="phase-title">应用阶段 (第9-12周)</h3>
            <div class="week-items">
              <div class="week-item" v-for="week in applicationWeeks" :key="week.number">
                <span class="week-number">第{{ week.number }}周</span>
                <span class="week-topic">{{ week.topic }}</span>
              </div>
            </div>
          </div>

          <div class="syllabus-phase">
            <h3 class="phase-title">综合阶段 (第13-16周)</h3>
            <div class="week-items">
              <div class="week-item" v-for="week in integrationWeeks" :key="week.number">
                <span class="week-number">第{{ week.number }}周</span>
                <span class="week-topic">{{ week.topic }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Assessment Section -->
    <div class="assessment-section">
      <div class="container">
        <h2 class="section-title">考核方式</h2>
        <div class="assessment-grid">
          <div class="assessment-item">
            <div class="assessment-icon">📝</div>
            <h4>平时作业</h4>
            <p>30%</p>
            <small>每周编程练习和理论作业</small>
          </div>
          <div class="assessment-item">
            <div class="assessment-icon">🧪</div>
            <h4>阶段测试</h4>
            <p>20%</p>
            <small>第5周和第10周</small>
          </div>
          <div class="assessment-item">
            <div class="assessment-icon">📊</div>
            <h4>项目实践</h4>
            <p>30%</p>
            <small>小组或个人项目</small>
          </div>
          <div class="assessment-item">
            <div class="assessment-icon">🎯</div>
            <h4>期末考核</h4>
            <p>20%</p>
            <small>综合案例分析和实践</small>
          </div>
        </div>
      </div>
    </div>

    <!-- Resources Section -->
    <div class="resources-section">
      <div class="container">
        <h2 class="section-title">学习资源</h2>
        <div class="resources-grid">
          <div class="resource-card">
            <h4>教材</h4>
            <ul>
              <li>《医学人工智能导论》</li>
              <li>《Python机器学习实战》</li>
              <li>《深度学习在医学中的应用》</li>
            </ul>
          </div>
          <div class="resource-card">
            <h4>在线资源</h4>
            <ul>
              <li>课程网站和论坛</li>
              <li>GitHub代码仓库</li>
              <li>医学数据集资源</li>
            </ul>
          </div>
          <div class="resource-card">
            <h4>软件工具</h4>
            <ul>
              <li>Python 3.8+</li>
              <li>Jupyter Notebook</li>
              <li>TensorFlow/PyTorch</li>
              <li>scikit-learn</li>
            </ul>
          </div>
        </div>
      </div>
    </div>

    <!-- Contact Section -->
    <div class="contact-section">
      <div class="container">
        <h2 class="section-title">联系我们</h2>
        <div class="contact-info">
          <p>如有任何问题或建议，请通过以下方式联系我们：</p>
          <div class="contact-details">
            <div class="contact-item">
              <strong>邮箱：</strong>
              <a href="mailto:sun.guanqun@hmc.edu.cn">sun.guanqun@hmc.edu.cn</a>
            </div>
            <div class="contact-item">
              <strong>单位：</strong>
              杭州医学院 信息工程学院实验教学中心
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

// 16周课程安排数据
const allWeeks = [
  { number: 1, topic: '我的人工智能第一堂课' },
  { number: 2, topic: '医学人工智能实践初体验' },
  { number: 3, topic: '医学人工智能与数据分析(冲突另补)' },
  { number: 4, topic: '机器学习实战（一）' },
  { number: 5, topic: '机器学习实战（二）（课后阶段测试一）' },
  { number: 6, topic: '有监督式学习理论与实战' },
  { number: 7, topic: '无监督式学习理论与实战' },
  { number: 8, topic: '神经网络与深度学习理论与实战' },
  { number: 9, topic: '医学自然语言处理小试牛刀' },
  { number: 10, topic: '医学图像分析小试牛刀（课后阶段测试二）' },
  { number: 11, topic: '医学大模型实战（一）' },
  { number: 12, topic: '医学大模型实战（二）' },
  { number: 13, topic: '医学数据分析实战（一）' },
  { number: 14, topic: '医学数据分析实战（二）' },
  { number: 15, topic: '医工交叉案例分析' },
  { number: 16, topic: '综合案例讨论与实践、课程实战考核' }
]

const foundationWeeks = computed(() => allWeeks.slice(0, 4))
const coreWeeks = computed(() => allWeeks.slice(4, 8))
const applicationWeeks = computed(() => allWeeks.slice(8, 12))
const integrationWeeks = computed(() => allWeeks.slice(12, 16))
</script>

<style scoped>
.course-introduction {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

/* Hero Section */
.hero-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 80px 0;
  text-align: center;
}

.hero-content {
  max-width: 800px;
  margin: 0 auto;
  padding: 0 20px;
}

.course-title {
  font-size: 3.5rem;
  font-weight: 700;
  margin-bottom: 1rem;
  text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
}

.course-subtitle {
  font-size: 1.8rem;
  font-weight: 300;
  margin-bottom: 2rem;
  opacity: 0.9;
}

.course-description {
  font-size: 1.2rem;
  line-height: 1.6;
  margin-bottom: 3rem;
  opacity: 0.95;
}

.course-meta {
  display: flex;
  justify-content: center;
  gap: 3rem;
  flex-wrap: wrap;
}

.meta-item {
  text-align: center;
}

.meta-label {
  display: block;
  font-size: 0.9rem;
  opacity: 0.8;
  margin-bottom: 0.5rem;
}

.meta-value {
  font-size: 1.3rem;
  font-weight: 600;
}

/* Container */
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

/* Info Section */
.info-section {
  padding: 80px 0;
  background: white;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 2rem;
}

.info-card {
  background: #f8f9fa;
  padding: 2rem;
  border-radius: 12px;
  border-left: 4px solid #667eea;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.info-title {
  font-size: 1.4rem;
  font-weight: 600;
  margin-bottom: 1rem;
  color: #2d3748;
}

.info-list {
  list-style: none;
  padding: 0;
}

.info-list li {
  padding: 0.5rem 0;
  border-bottom: 1px solid #e2e8f0;
}

.info-list li:last-child {
  border-bottom: none;
}

.team-info {
  line-height: 1.6;
}

.instructor, .affiliation {
  margin-bottom: 1rem;
}

.contact-info {
  font-size: 0.9rem;
  color: #718096;
}

/* Syllabus Section */
.syllabus-section {
  padding: 80px 0;
  background: #f7fafc;
}

.section-title {
  font-size: 2.5rem;
  text-align: center;
  margin-bottom: 3rem;
  color: #2d3748;
  font-weight: 600;
}

.syllabus-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 2rem;
}

.syllabus-phase {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  border-top: 4px solid #48bb78;
}

.phase-title {
  font-size: 1.3rem;
  font-weight: 600;
  margin-bottom: 1.5rem;
  color: #2d3748;
}

.week-items {
  space-y: 1rem;
}

.week-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.75rem 0;
  border-bottom: 1px solid #e2e8f0;
}

.week-item:last-child {
  border-bottom: none;
}

.week-number {
  font-weight: 600;
  color: #667eea;
  min-width: 60px;
}

.week-topic {
  flex: 1;
  text-align: right;
  font-size: 0.9rem;
}

/* Assessment Section */
.assessment-section {
  padding: 80px 0;
  background: white;
}

.assessment-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 2rem;
}

.assessment-item {
  text-align: center;
  padding: 2rem;
  background: #f8f9fa;
  border-radius: 12px;
  transition: transform 0.3s ease;
}

.assessment-item:hover {
  transform: translateY(-5px);
}

.assessment-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.assessment-item h4 {
  font-size: 1.2rem;
  margin-bottom: 0.5rem;
  color: #2d3748;
}

.assessment-item p {
  font-size: 1.5rem;
  font-weight: 700;
  color: #667eea;
  margin-bottom: 0.5rem;
}

.assessment-item small {
  color: #718096;
  font-size: 0.9rem;
}

/* Resources Section */
.resources-section {
  padding: 80px 0;
  background: #f7fafc;
}

.resources-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 2rem;
}

.resource-card {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.resource-card h4 {
  font-size: 1.3rem;
  margin-bottom: 1rem;
  color: #2d3748;
}

.resource-card ul {
  list-style: none;
  padding: 0;
}

.resource-card li {
  padding: 0.5rem 0;
  border-bottom: 1px solid #e2e8f0;
}

.resource-card li:last-child {
  border-bottom: none;
}

/* Contact Section */
.contact-section {
  padding: 80px 0;
  background: #2d3748;
  color: white;
  text-align: center;
}

.contact-section .section-title {
  color: white;
}

.contact-info {
  max-width: 600px;
  margin: 0 auto;
}

.contact-details {
  margin-top: 2rem;
}

.contact-item {
  margin-bottom: 1rem;
  font-size: 1.1rem;
}

.contact-item a {
  color: #63b3ed;
  text-decoration: none;
}

.contact-item a:hover {
  text-decoration: underline;
}

/* Responsive Design */
@media (max-width: 768px) {
  .course-title {
    font-size: 2.5rem;
  }

  .course-subtitle {
    font-size: 1.4rem;
  }

  .course-meta {
    gap: 1.5rem;
  }

  .info-grid,
  .syllabus-grid,
  .assessment-grid,
  .resources-grid {
    grid-template-columns: 1fr;
  }

  .week-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
  }

  .week-topic {
    text-align: left;
  }
}
</style>