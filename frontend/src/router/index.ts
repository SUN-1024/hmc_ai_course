import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/pages/LoginPage.vue')
  },
  {
    path: '/',
    component: () => import('@/layouts/AppLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: '', redirect: '/courses' },
      {
        path: 'courses',
        name: 'Courses',
        component: () => import('@/pages/CourseListPage.vue')
      },
      {
        path: 'courses/:courseId',
        name: 'CourseDetail',
        component: () => import('@/pages/CourseDetailPage.vue'),
        props: true
      },
      {
        path: 'assignments/:assignmentId',
        name: 'AssignmentDetail',
        component: () => import('@/pages/AssignmentDetailPage.vue'),
        props: true
      },
      {
        path: 'admin/users',
        name: 'AdminUsers',
        component: () => import('@/pages/admin/AdminUsersPage.vue'),
        meta: { roles: ['admin'] }
      },
      {
        path: 'admin/classrooms',
        name: 'AdminClassrooms',
        component: () => import('@/pages/admin/AdminClassroomsPage.vue'),
        meta: { roles: ['admin'] }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/pages/ProfilePage.vue')
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/courses'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to) => {
  const authStore = useAuthStore()
  const token = localStorage.getItem('access_token')
  if (!authStore.isAuthenticated && token) {
    try {
      await authStore.fetchMe()
    } catch (error) {
      console.error('Failed to fetch user session', error)
      authStore.logout()
    }
  }

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }

  if (to.meta.roles && typeof to.meta.roles !== 'string') {
    const roles = to.meta.roles as string[]
    if (!roles.includes(authStore.role ?? '')) {
      return { path: '/courses' }
    }
  }

  if (to.path === '/login' && authStore.isAuthenticated) {
    return { path: '/courses' }
  }

  return true
})

export default router
