export interface Flat {
  id: string
  building_id: string
  building_name: string
  flat_number: string
  floor: number
  flat_type: string
  area_sqft: number | null
  bedrooms: number | null
  bathrooms: number | null
  status: 'occupied' | 'vacant' | 'under_maintenance'
  monthly_rent: number | null
  maintenance_amount: number
  created_at: string
  updated_at: string
}

export interface FlatCreateRequest {
  building_id: string
  flat_number: string
  floor: number
  flat_type: string
  area_sqft?: number
  bedrooms?: number
  bathrooms?: number
  monthly_rent?: number
  maintenance_amount: number
}

export interface FlatUpdateRequest extends Partial<FlatCreateRequest> {
  status?: 'occupied' | 'vacant' | 'under_maintenance'
}
