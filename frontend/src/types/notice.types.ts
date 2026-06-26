export type NoticeStatus = 'draft' | 'published' | 'expired'
export type NoticeCategory =
  | 'general'
  | 'maintenance'
  | 'meeting'
  | 'payment'
  | 'rules'
  | 'emergency'
  | 'event'

export interface Notice {
  id: string
  building_id: string
  building_name: string
  title: string
  content: string
  category: NoticeCategory
  status: NoticeStatus
  publish_date: string | null
  expiry_date: string | null
  is_pinned: boolean
  attachments: string[]
  created_by: string
  created_by_name: string
  created_at: string
  updated_at: string
}

export interface NoticeCreateRequest {
  building_id: string
  title: string
  content: string
  category: NoticeCategory
  publish_date?: string
  expiry_date?: string
  is_pinned?: boolean
}

export interface NoticeUpdateRequest extends Partial<NoticeCreateRequest> {
  status?: NoticeStatus
}

export interface NoticeQueryParams {
  page?: number
  page_size?: number
  building_id?: string
  status?: NoticeStatus
  category?: NoticeCategory
  search?: string
}
