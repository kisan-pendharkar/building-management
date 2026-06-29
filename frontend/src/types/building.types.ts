export interface Building {
  id: string
  name: string
  address: string
  city: string
  state: string
  pincode: string
  total_floors: number
  total_flats: number
  registration_no: string | null
  year_built: number | null
  contact_email: string | null
  contact_phone: string | null
  amenities: string[]
  status: 'active' | 'inactive'
  created_at: string
  updated_at: string
}

export interface BuildingCreateRequest {
  name: string
  address: string
  city: string
  state: string
  pincode: string
  total_floors: number
  total_flats: number
  registration_no?: string
  year_built?: number
  contact_email?: string
  contact_phone?: string
  amenities?: string[]
}

export interface BuildingUpdateRequest extends Partial<BuildingCreateRequest> {}

export interface BuildingStats {
  total_flats: number
  occupied_flats: number
  vacant_flats: number
  total_members: number
}
