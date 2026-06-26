export type MaintenanceStatus = 'pending' | 'paid' | 'overdue' | 'waived'
export type PaymentMethod = 'cash' | 'bank_transfer' | 'upi' | 'cheque' | 'online'

export interface MaintenanceBill {
  id: string
  building_id: string
  building_name: string
  flat_id: string
  flat_number: string
  member_id: string
  member_name: string
  month: number
  year: number
  amount: number
  due_date: string
  status: MaintenanceStatus
  paid_date: string | null
  payment_method: PaymentMethod | null
  transaction_id: string | null
  late_fee: number
  penalty: number
  discount: number
  total_amount: number
  notes: string | null
  receipt_number: string | null
  created_at: string
  updated_at: string
}

export interface MaintenanceBillCreateRequest {
  building_id: string
  flat_id: string
  member_id: string
  month: number
  year: number
  amount: number
  due_date: string
  late_fee?: number
  notes?: string
}

export interface BulkGenerateRequest {
  building_id: string
  month: number
  year: number
  due_date: string
}

export interface PaymentRequest {
  payment_method: PaymentMethod
  transaction_id?: string
  paid_date: string
  notes?: string
}

export interface MaintenanceQueryParams {
  page?: number
  page_size?: number
  building_id?: string
  status?: MaintenanceStatus
  month?: number
  year?: number
  member_id?: string
  search?: string
}
