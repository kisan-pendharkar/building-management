import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  getNotificationsApi,
  getUnreadCountApi,
  markNotificationReadApi,
  markAllNotificationsReadApi,
  deleteNotificationApi,
} from '@/api/notificationApi'
import type { NotificationQueryParams } from '@/types/notification.types'
import { useAuthStore } from '@/store/authStore'

export const useNotifications = (params?: NotificationQueryParams) => {
  const { isAuthenticated } = useAuthStore()
  return useQuery({
    queryKey: ['notifications', params],
    queryFn: () => getNotificationsApi(params),
    enabled: isAuthenticated,
    refetchInterval: 30000,
  })
}

export const useUnreadCount = () => {
  const { isAuthenticated } = useAuthStore()
  return useQuery({
    queryKey: ['notifications', 'unread-count'],
    queryFn: getUnreadCountApi,
    enabled: isAuthenticated,
    refetchInterval: 30000,
  })
}

export const useMarkNotificationRead = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => markNotificationReadApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notifications'] })
    },
  })
}

export const useMarkAllNotificationsRead = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: markAllNotificationsReadApi,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notifications'] })
      toast.success('All notifications marked as read')
    },
  })
}

export const useDeleteNotification = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => deleteNotificationApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notifications'] })
    },
  })
}
