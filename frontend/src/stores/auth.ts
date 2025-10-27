import { defineStore } from 'pinia'
import http from '@/api/http'
import type { User } from '@/types'

interface AuthState {
  user: User | null
  loading: boolean
}

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    user: null,
    loading: false
  }),
  getters: {
    isAuthenticated: (state) => !!state.user,
    role: (state) => state.user?.role ?? null
  },
  actions: {
    async login(username: string, password: string) {
      this.loading = true
      try {
        const formData = new URLSearchParams()
        formData.append('username', username)
        formData.append('password', password)
        const { data } = await http.post('/auth/token', formData, {
          headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
        })
        localStorage.setItem('access_token', data.access_token)
        await this.fetchMe()
      } finally {
        this.loading = false
      }
    },
    async fetchMe() {
      this.loading = true
      try {
        const { data } = await http.get<User>('/auth/me')
        this.user = data
      } finally {
        this.loading = false
      }
    },
    logout() {
      localStorage.removeItem('access_token')
      this.user = null
    }
  }
})
