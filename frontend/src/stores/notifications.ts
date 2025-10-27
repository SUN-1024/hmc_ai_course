import { defineStore } from 'pinia'
import http from '@/api/http'
import type { Notification } from '@/types'

interface NotificationState {
  items: Notification[]
  loading: boolean
}

export const useNotificationStore = defineStore('notifications', {
  state: (): NotificationState => ({
    items: [],
    loading: false
  }),
  getters: {
    unreadCount: (state) => state.items.filter((item) => item.status !== 'read').length
  },
  actions: {
    async fetchNotifications() {
      this.loading = true
      try {
        const { data } = await http.get<Notification[]>('/notifications')
        this.items = data
      } finally {
        this.loading = false
      }
    },
    async markAsRead(id: number) {
      const { data } = await http.patch<Notification>(`/notifications/${id}`, {
        mark_read: true
      })
      const index = this.items.findIndex((item) => item.id === id)
      if (index >= 0) {
        this.items[index] = data
      }
    }
  }
})
