import { apiClient } from './axiosInstance'
import { PaginatedResponse } from '@/types/common.types'
import { Notification, NotificationQueryParams } from '@/types/notification.types'

export const getNotificationsApi = (params?: NotificationQueryParams): Promise<PaginatedResponse<Notification>> =>
  apiClient.get('/notifications', { params }).then((r) => r.data)

export const getUnreadCountApi = (): Promise<{ count: number }> =>
  apiClient.get('/notifications/unread-count').then((r) => r.data)

export const markNotificationReadApi = (id: string): Promise<Notification> =>
  apiClient.patch(`/notifications/${id}/read`).then((r) => r.data)

export const markAllNotificationsReadApi = (): Promise<{ message: string }> =>
  apiClient.post('/notifications/mark-all-read').then((r) => r.data)

export const deleteNotificationApi = (id: string): Promise<void> =>
  apiClient.delete(`/notifications/${id}`).then((r) => r.data)
