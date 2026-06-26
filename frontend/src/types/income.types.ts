export type IncomeCategory =
  | 'maintenance'
  | 'rent'
  | 'parking'
  | 'amenity'
  | 'penalty'
  | 'other'

export interface Income {
  id: string
  building_id: string
  building_name: string
  title: string
  description: string | null
  category: IncomeCategory
  amount: number
  income_date: string
  member_id: string | null
  member_name: string | null
  payment_method: string | null
  reference_number: string | null
  notes: string | null
  created_by: string
  created_at: string
  updated_at: string
}

export interface IncomeCreateRequest {
  building_id: string
  title: string
  description?: string
  category: IncomeCategory
  amount: number
  income_date: string
  member_id?: string
  payment_method?: string
  reference_number?: string
  notes?: string
}

export interface IncomeQueryParams {
  page?: number
  page_size?: number
  building_id?: string
  category?: IncomeCategory
  start_date?: string
  end_date?: string
  member_id?: string
  search?: string
}
