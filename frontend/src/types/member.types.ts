export type MemberType = 'owner' | 'tenant'
export type MemberStatus = 'active' | 'inactive' | 'moved_out'

export interface Vehicle {
  id?: string
  vehicle_number: string
  vehicle_type: string
}

export interface EmergencyContact {
  name: string
  phone: string
  relationship?: string
}

export interface Member {
  id: string
  user_id: string
  building_id: string
  building_name: string
  flat_id: string
  flat_number: string
  first_name: string
  last_name: string
  email: string
  phone: string
  alternate_phone: string | null
  member_type: MemberType
  status: MemberStatus
  id_proof_type: string | null
  id_proof_number: string | null
  id_proof_document: string | null
  profile_photo: string | null
  move_in_date: string
  move_out_date: string | null
  emergency_contact: EmergencyContact | null
  vehicles: Vehicle[]
  created_at: string
  updated_at: string
}

export interface MemberCreateRequest {
  building_id: string
  flat_id: string
  first_name: string
  last_name: string
  email: string
  phone: string
  alternate_phone?: string
  member_type: MemberType
  id_proof_type?: string
  id_proof_number?: string
  move_in_date: string
  emergency_contact?: EmergencyContact
  vehicles?: Vehicle[]
}

export interface MemberUpdateRequest extends Partial<MemberCreateRequest> {
  status?: MemberStatus
  move_out_date?: string
}
