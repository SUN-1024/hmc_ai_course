<template>
  <div class="app-layout">
    <el-container class="layout-container">
      <el-header class="layout-header">
        <div class="logo">
          <span class="institution-name">杭州医学院</span>
          <span class="platform-name">AI 实验平台</span>
        </div>
        <div class="spacer" />
        <div v-if="authStore.isAuthenticated">
          <el-popover
            placement="bottom"
            width="360"
            trigger="click"
            @show="handleNotificationsOpen"
          >
            <template #reference>
              <el-badge :value="notificationStore.unreadCount" :hidden="!notificationStore.unreadCount">
                <el-button text class="icon-button">
                  <el-icon><bell /></el-icon>
                </el-button>
              </el-badge>
            </template>
            <div class="notification-header">
              <span>通知中心</span>
              <el-button
                size="small"
                text
                :loading="notificationStore.loading"
                @click="notificationStore.fetchNotifications"
              >刷新</el-button>
            </div>
            <el-scrollbar max-height="300px" class="notification-list">
              <el-empty v-if="!notificationStore.items.length" description="暂无通知" />
              <div
                v-for="item in notificationStore.items"
                :key="item.id"
                class="notification-item"
                :class="{ unread: item.status !== 'read' }"
              >
                <div class="notification-title">{{ item.title }}</div>
                <div class="notification-message">{{ item.message }}</div>
                <div class="notification-footer">
                  <span>{{ formatDate(item.created_at) }}</span>
                  <el-button
                    v-if="item.status !== 'read'"
                    type="primary"
                    link
                    size="small"
                    @click="notificationStore.markAsRead(item.id)"
                  >标记已读</el-button>
                </div>
              </div>
            </el-scrollbar>
          </el-popover>
          <el-dropdown>
            <span class="el-dropdown-link">
              {{ authStore.user.full_name || authStore.user.username }}
              <el-icon><arrow-down /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="goProfile">个人中心</el-dropdown-item>
                <el-dropdown-item divided @click="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
        <div v-else class="anonymous-actions">
          <el-button type="primary" @click="goLogin">登录</el-button>
          <el-button @click="goCourseIntroduction">课程介绍</el-button>
        </div>
      </el-header>
      <el-container>
        <el-aside width="220px" class="layout-aside">
          <el-menu :default-active="activeMenu" router>
            <el-menu-item index="/course-introduction">
              <el-icon><reading /></el-icon>
              <span>课程介绍</span>
            </el-menu-item>
            <el-menu-item index="/syllabus">
              <el-icon><document /></el-icon>
              <span>课程大纲</span>
            </el-menu-item>
            <template v-if="authStore.isAuthenticated">
              <el-menu-item index="/courses">
                <el-icon><collection /></el-icon>
                <span>课程总览</span>
              </el-menu-item>
              <el-menu-item index="/profile">
                <el-icon><user /></el-icon>
                <span>个人中心</span>
              </el-menu-item>
              <template v-if="['admin'].includes(authStore.role || '')">
                <el-sub-menu index="admin">
                  <template #title>
                    <el-icon><setting /></el-icon>
                    <span>系统管理</span>
                  </template>
                  <el-menu-item index="/admin/users">用户管理</el-menu-item>
                  <el-menu-item index="/admin/classrooms">班级管理</el-menu-item>
                </el-sub-menu>
              </template>
            </template>
            <template v-else>
              <el-menu-item index="/login">
                <el-icon><user-filled /></el-icon>
                <span>登录系统</span>
              </el-menu-item>
            </template>
          </el-menu>
        </el-aside>
        <el-main class="layout-main">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useNotificationStore } from '@/stores/notifications'
import { ArrowDown, Bell, Reading, Setting, User, Collection, UserFilled } from '@element-plus/icons-vue'
import dayjs from 'dayjs'

const authStore = useAuthStore()
const notificationStore = useNotificationStore()
const route = useRoute()
const router = useRouter()

const activeMenu = computed(() => route.path)

function goProfile() {
  router.push('/profile')
}

function goLogin() {
  router.push('/login')
}

function goCourseIntroduction() {
  router.push('/course-introduction')
}

function logout() {
  authStore.logout()
  router.replace('/course-introduction')
}

function handleNotificationsOpen() {
  if (!notificationStore.items.length) {
    notificationStore.fetchNotifications()
  }
}

function formatDate(value: string) {
  return dayjs(value).format('YYYY-MM-DD HH:mm')
}

onMounted(() => {
  if (authStore.isAuthenticated) {
    notificationStore.fetchNotifications()
  }
})
</script>

<style scoped>
.app-layout, .layout-container {
  height: 100vh;
}

.layout-header {
  display: flex;
  align-items: center;
  border-bottom: 1px solid #ebeef5;
  padding: 0 24px;
}

.logo {
  font-weight: 600;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  line-height: 1.2;
}

.institution-name {
  font-size: 16px;
  color: #409eff;
}

.platform-name {
  font-size: 14px;
  color: #606266;
}

.spacer {
  flex: 1;
}

.icon-button {
  padding: 0 8px;
}

.anonymous-actions {
  display: flex;
  gap: 12px;
}

.layout-aside {
  border-right: 1px solid #ebeef5;
  background: #fff;
  padding-top: 16px;
}

.layout-main {
  background: #f5f7fa;
  padding: 24px;
  overflow: auto;
}

.notification-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.notification-list {
  max-height: 300px;
}

.notification-item {
  padding: 12px;
  border-radius: 8px;
  border: 1px solid #ebeef5;
  margin-bottom: 8px;
  background: #f9fafc;
}

.notification-item.unread {
  border-color: #409eff;
  background: #ecf5ff;
}

.notification-title {
  font-weight: 600;
  margin-bottom: 4px;
}

.notification-message {
  font-size: 14px;
  color: #606266;
}

.notification-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 8px;
  font-size: 12px;
  color: #909399;
}
</style>
