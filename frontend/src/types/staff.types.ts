export type StaffRole =
  | 'security_guard'
  | 'cleaner'
  | 'plumber'
  | 'electrician'
  | 'lift_operator'
  | 'manager'
  | 'accountant'
  | 'other'

export type StaffStatus = 'active' | 'inactive' | 'on_leave' | 'terminated'

export interface Staff {
  id: string
  building_id: string
  building_name: string
  first_name: string
  last_name: string
  email: string | null
  phone: string
  alternate_phone: string | null
  role: StaffRole
  department: string | null
  salary: number | null
  join_date: string
  end_date: string | null
  status: StaffStatus
  id_proof_type: string | null
  id_proof_number: string | null
  address: string | null
  profile_photo: string | null
  created_at: string
  updated_at: string
}

export interface StaffCreateRequest {
  building_id: string
  first_name: string
  last_name: string
  email?: string
  phone: string
  alternate_phone?: string
  role: StaffRole
  department?: string
  salary?: number
  join_date: string
  id_proof_type?: string
  id_proof_number?: string
  address?: string
}

export interface StaffUpdateRequest extends Partial<StaffCreateRequest> {
  status?: StaffStatus
  end_date?: string
}

export interface StaffQueryParams {
  page?: number
  page_size?: number
  building_id?: string
  role?: StaffRole
  status?: StaffStatus
  search?: string
}
