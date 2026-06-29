export type ComplaintStatus = 'open' | 'in_progress' | 'resolved' | 'closed'
export type ComplaintPriority = 'low' | 'medium' | 'high' | 'urgent'
export type ComplaintCategory =
  | 'plumbing'
  | 'electrical'
  | 'structural'
  | 'security'
  | 'noise'
  | 'cleanliness'
  | 'parking'
  | 'elevator'
  | 'other'

export interface ComplaintImage {
  id: string
  image_url: string
  uploaded_at: string
}

export interface ComplaintHistory {
  id: string
  status: ComplaintStatus
  note: string
  changed_by: string
  changed_at: string
}

export interface Complaint {
  id: string
  complaint_no: string
  building_id: string
  building_name: string
  flat_id: string
  flat_number: string
  member_id: string
  member_name: string
  title: string
  description: string
  category: ComplaintCategory
  priority: ComplaintPriority
  status: ComplaintStatus
  assigned_to: string | null
  assigned_staff_name: string | null
  resolution_note: string | null
  resolved_date: string | null
  images: ComplaintImage[]
  history: ComplaintHistory[]
  created_at: string
  updated_at: string
}

export interface ComplaintCreateRequest {
  building_id: string
  flat_id: string
  title: string
  description: string
  category: ComplaintCategory
  priority: ComplaintPriority
}

export interface ComplaintUpdateRequest {
  status?: ComplaintStatus
  assigned_to?: string
  resolution_note?: string
  priority?: ComplaintPriority
}

export interface ComplaintQueryParams {
  page?: number
  page_size?: number
  building_id?: string
  status?: ComplaintStatus
  priority?: ComplaintPriority
  category?: ComplaintCategory
  member_id?: string
  search?: string
}
