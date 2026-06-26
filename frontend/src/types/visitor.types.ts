export type VisitorPurpose =
  | 'personal'
  | 'delivery'
  | 'service'
  | 'official'
  | 'other'

export interface Visitor {
  id: string
  building_id: string
  building_name: string
  flat_id: string
  flat_number: string
  member_id: string | null
  member_name: string | null
  visitor_name: string
  visitor_phone: string
  visitor_email: string | null
  purpose: VisitorPurpose
  id_proof_type: string | null
  id_proof_number: string | null
  vehicle_number: string | null
  check_in_time: string
  check_out_time: string | null
  host_name: string
  notes: string | null
  created_at: string
}

export interface VisitorCheckInRequest {
  building_id: string
  flat_id: string
  visitor_name: string
  visitor_phone: string
  visitor_email?: string
  purpose: VisitorPurpose
  id_proof_type?: string
  id_proof_number?: string
  vehicle_number?: string
  host_name: string
  notes?: string
}

export interface VisitorQueryParams {
  page?: number
  page_size?: number
  building_id?: string
  flat_id?: string
  purpose?: VisitorPurpose
  start_date?: string
  end_date?: string
  active_only?: boolean
  search?: string
}
