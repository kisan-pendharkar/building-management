export type NotificationType =
  | 'maintenance_due'
  | 'maintenance_paid'
  | 'complaint_update'
  | 'notice'
  | 'visitor'
  | 'payment'
  | 'system'
  | 'announcement'

export interface Notification {
  id: string
  user_id: string
  type: NotificationType
  title: string
  message: string
  is_read: boolean
  related_resource_type: string | null
  related_resource_id: string | null
  action_url: string | null
  created_at: string
}

export interface NotificationQueryParams {
  page?: number
  page_size?: number
  is_read?: boolean
  type?: NotificationType
}
