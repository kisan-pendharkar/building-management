import { apiClient } from './axiosInstance'
import { PaginatedResponse } from '@/types/common.types'
import { Expense, ExpenseCreateRequest, ExpenseUpdateRequest, ExpenseQueryParams } from '@/types/expense.types'

export const getExpensesApi = (params?: ExpenseQueryParams): Promise<PaginatedResponse<Expense>> =>
  apiClient.get('/expenses', { params }).then((r) => r.data)

export const getExpenseApi = (id: string): Promise<Expense> =>
  apiClient.get(`/expenses/${id}`).then((r) => r.data)

export const createExpenseApi = (data: ExpenseCreateRequest): Promise<Expense> =>
  apiClient.post('/expenses', data).then((r) => r.data)

export const updateExpenseApi = (id: string, data: ExpenseUpdateRequest): Promise<Expense> =>
  apiClient.patch(`/expenses/${id}`, data).then((r) => r.data)

export const deleteExpenseApi = (id: string): Promise<void> =>
  apiClient.delete(`/expenses/${id}`).then((r) => r.data)

export const approveExpenseApi = (id: string): Promise<Expense> =>
  apiClient.post(`/expenses/${id}/approve`).then((r) => r.data)

export const rejectExpenseApi = (id: string, reason: string): Promise<Expense> =>
  apiClient.post(`/expenses/${id}/reject`, { reason }).then((r) => r.data)

export const uploadExpenseInvoiceApi = (id: string, file: File): Promise<Expense> => {
  const formData = new FormData()
  formData.append('invoice', file)
  return apiClient
    .post(`/expenses/${id}/invoice`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    .then((r) => r.data)
}
