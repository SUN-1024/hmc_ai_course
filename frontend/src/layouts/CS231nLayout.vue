<template>
  <div class="cs231n-layout">
    <!-- Top Navigation Bar -->
    <nav class="top-nav">
      <div class="nav-container">
        <div class="nav-left">
          <router-link to="/" class="course-title">
            <span class="course-name">医学人工智能零基础实战</span>
            <span class="institution">杭州医学院</span>
          </router-link>
        </div>
        <div class="nav-center">
          <div class="nav-links">
            <router-link to="/syllabus" class="nav-link">
              <span class="nav-icon">📚</span>
              课程大纲
            </router-link>
            <router-link to="/assignments" class="nav-link" v-if="authStore.isAuthenticated">
              <span class="nav-icon">📝</span>
              作业提交
            </router-link>
            <router-link to="/profile" class="nav-link" v-if="authStore.isAuthenticated">
              <span class="nav-icon">👤</span>
              个人中心
            </router-link>
            <router-link to="/feedback" class="nav-link" v-if="authStore.isAuthenticated">
              <span class="nav-icon">💬</span>
              意见反馈
            </router-link>
            <router-link to="/course-introduction" class="nav-link">
              <span class="nav-icon">🏫</span>
              课程介绍
            </router-link>
          </div>
        </div>
        <div class="nav-right">
          <div v-if="authStore.isAuthenticated" class="user-section">
            <el-dropdown>
              <span class="user-info">
                <span class="user-name">{{ authStore.user.full_name || authStore.user.username }}</span>
                <el-icon><arrow-down /></el-icon>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item @click="goProfile">个人中心</el-dropdown-item>
                  <el-dropdown-item
                    v-if="authStore.role === 'admin' || authStore.role === 'teacher'"
                    @click="goAdminCourses"
                    divided
                  >
                    课程管理
                  </el-dropdown-item>
                  <el-dropdown-item
                    v-if="authStore.role === 'admin' || authStore.role === 'teacher'"
                    @click="goGradeExport"
                  >
                    成绩导出
                  </el-dropdown-item>
                  <el-dropdown-item
                    v-if="authStore.role === 'admin'"
                    @click="goAdminUsers"
                  >
                    用户管理
                  </el-dropdown-item>
                  <el-dropdown-item @click="logout" divided>退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
          <div v-else class="auth-section">
            <el-button type="primary" @click="goLogin" class="login-btn">
              登录系统
            </el-button>
          </div>
        </div>
      </div>
    </nav>

    <!-- Main Content -->
    <main class="main-content">
      <router-view />
    </main>

    <!-- Footer -->
    <footer class="cs231n-footer">
      <div class="footer-container">
        <div class="footer-info">
          <p>杭州医学院 信息工程学院实验教学中心</p>
          <p>医学人工智能实践课程 © 2025</p>
        </div>
        <div class="footer-contact">
          <p>联系教师: 孙冠群</p>
          <p>邮箱: sun.guanqun@hmc.edu.cn</p>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'
import { ArrowDown } from '@element-plus/icons-vue'

const authStore = useAuthStore()
const router = useRouter()

function goLogin() {
  router.push('/login')
}

function goProfile() {
  router.push('/profile')
}

function goAdminCourses() {
  router.push('/admin/courses')
}

function goGradeExport() {
  router.push('/teacher/grade-export')
}

function goAdminUsers() {
  router.push('/admin/users')
}

function logout() {
  authStore.logout()
  router.replace('/')
}
</script>

<style scoped>
.cs231n-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
}

/* Top Navigation */
.top-nav {
  background: #fff;
  border-bottom: 3px solid #2c5aa0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 1000;
}

.nav-container {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  height: 70px;
}

.nav-left {
  flex: 0 0 auto;
}

.course-title {
  text-decoration: none;
  color: #2c5aa0;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  line-height: 1.2;
}

.course-name {
  font-size: 18px;
  font-weight: 700;
  color: #2c5aa0;
}

.institution {
  font-size: 14px;
  color: #6c757d;
  font-weight: 500;
}

.nav-center {
  flex: 1;
  display: flex;
  justify-content: center;
}

.nav-links {
  display: flex;
  gap: 32px;
  align-items: center;
}

.nav-link {
  text-decoration: none;
  color: #495057;
  font-weight: 500;
  font-size: 16px;
  padding: 8px 16px;
  border-radius: 6px;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 8px;
}

.nav-link:hover,
.nav-link.router-link-active {
  background: #2c5aa0;
  color: #fff;
  transform: translateY(-2px);
}

.nav-icon {
  font-size: 16px;
}

.nav-right {
  flex: 0 0 auto;
}

.user-section {
  display: flex;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  border-radius: 6px;
  background: #f8f9fa;
  cursor: pointer;
  transition: all 0.3s ease;
}

.user-info:hover {
  background: #e9ecef;
}

.user-name {
  font-weight: 500;
  color: #495057;
}

.auth-section {
  display: flex;
  align-items: center;
}

.login-btn {
  background: linear-gradient(135deg, #2c5aa0, #3a6bc0);
  border: none;
  border-radius: 8px;
  padding: 10px 24px;
  font-weight: 600;
  transition: all 0.3s ease;
}

.login-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(44, 90, 160, 0.3);
}

/* Main Content */
.main-content {
  flex: 1;
  padding: 32px 24px;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}

/* Footer */
.cs231n-footer {
  background: #2c5aa0;
  color: #fff;
  padding: 24px 0;
  margin-top: auto;
}

.footer-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.footer-info p,
.footer-contact p {
  margin: 4px 0;
  font-size: 14px;
  opacity: 0.9;
}

.footer-contact {
  text-align: right;
}

/* Responsive Design */
@media (max-width: 768px) {
  .nav-container {
    padding: 0 16px;
    height: 60px;
  }

  .course-name {
    font-size: 16px;
  }

  .institution {
    font-size: 12px;
  }

  .nav-links {
    gap: 16px;
  }

  .nav-link {
    font-size: 14px;
    padding: 6px 12px;
  }

  .main-content {
    padding: 24px 16px;
  }

  .footer-container {
    flex-direction: column;
    gap: 16px;
    text-align: center;
  }

  .footer-contact {
    text-align: center;
  }
}
</style>