export type ExpenseStatus = 'pending' | 'approved' | 'rejected' | 'paid'
export type ExpenseCategory =
  | 'maintenance'
  | 'utilities'
  | 'security'
  | 'cleaning'
  | 'repairs'
  | 'salary'
  | 'insurance'
  | 'taxes'
  | 'miscellaneous'

export interface Expense {
  id: string
  building_id: string
  building_name: string
  title: string
  description: string | null
  category: ExpenseCategory
  amount: number
  expense_date: string
  vendor_name: string | null
  vendor_phone: string | null
  invoice_number: string | null
  invoice_document: string | null
  status: ExpenseStatus
  approved_by: string | null
  approved_date: string | null
  notes: string | null
  created_by: string
  created_at: string
  updated_at: string
}

export interface ExpenseCreateRequest {
  building_id: string
  title: string
  description?: string
  category: ExpenseCategory
  amount: number
  expense_date: string
  vendor_name?: string
  vendor_phone?: string
  invoice_number?: string
  notes?: string
}

export interface ExpenseUpdateRequest extends Partial<ExpenseCreateRequest> {}

export interface ExpenseQueryParams {
  page?: number
  page_size?: number
  building_id?: string
  category?: ExpenseCategory
  status?: ExpenseStatus
  start_date?: string
  end_date?: string
  search?: string
}
