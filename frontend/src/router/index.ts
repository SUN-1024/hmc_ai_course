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
    component: () => import('@/layouts/CS231nLayout.vue'),
    meta: { requiresAuth: false },
    children: [
      { path: '', redirect: '/course-introduction' },
      {
        path: 'courses',
        name: 'Courses',
        component: () => import('@/pages/CourseListPage.vue')
      },
      {
        path: 'course-introduction',
        name: 'CourseIntroduction',
        component: () => import('@/pages/CourseIntroductionPage.vue')
      },
      {
        path: 'syllabus',
        name: 'Syllabus',
        component: () => import('@/pages/SyllabusPage.vue')
      },
      {
        path: 'assignments',
        name: 'Assignments',
        component: () => import('@/pages/AssignmentsPage.vue'),
        meta: { requiresAuth: true }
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
        path: 'admin/courses',
        name: 'AdminCourses',
        component: () => import('@/pages/admin/AdminCoursesPage.vue'),
        meta: { roles: ['admin', 'teacher'] }
      },
      {
        path: 'admin/syllabus',
        name: 'AdminSyllabus',
        component: () => import('@/pages/admin/AdminSyllabusPage.vue'),
        meta: { roles: ['admin', 'teacher'] }
      },
      {
        path: 'admin/assignments',
        name: 'AdminAssignments',
        component: () => import('@/pages/admin/AdminAssignmentsPage.vue'),
        meta: { roles: ['admin', 'teacher'] }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/pages/ProfilePage.vue')
      },
      {
        path: 'code-viewer-demo',
        name: 'CodeViewerDemo',
        component: () => import('@/pages/CodeViewerDemoPage.vue')
      },
      {
        path: 'teacher-dashboard',
        name: 'TeacherDashboard',
        component: () => import('@/pages/TeacherDashboard.vue'),
        meta: { roles: ['admin', 'teacher'] }
      },
      {
        path: 'teacher/grade-export',
        name: 'TeacherGradeExport',
        component: () => import('@/pages/teacher/TeacherGradeExportPage.vue'),
        meta: { roles: ['admin', 'teacher'] }
      },
      {
        path: 'feedback',
        name: 'Feedback',
        component: () => import('@/pages/FeedbackPage.vue'),
        meta: { requiresAuth: true }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/course-introduction'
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
