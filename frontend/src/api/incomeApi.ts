import { apiClient } from './axiosInstance'
import { PaginatedResponse } from '@/types/common.types'
import { Income, IncomeCreateRequest, IncomeQueryParams } from '@/types/income.types'

export const getIncomesApi = (params?: IncomeQueryParams): Promise<PaginatedResponse<Income>> =>
  apiClient.get('/income', { params }).then((r) => r.data)

export const getIncomeApi = (id: string): Promise<Income> =>
  apiClient.get(`/income/${id}`).then((r) => r.data)

export const createIncomeApi = (data: IncomeCreateRequest): Promise<Income> =>
  apiClient.post('/income', data).then((r) => r.data)

export const updateIncomeApi = (id: string, data: Partial<IncomeCreateRequest>): Promise<Income> =>
  apiClient.patch(`/income/${id}`, data).then((r) => r.data)

export const deleteIncomeApi = (id: string): Promise<void> =>
  apiClient.delete(`/income/${id}`).then((r) => r.data)

export const getIncomeSummaryApi = (params?: IncomeQueryParams): Promise<{ total: number; by_category: Record<string, number> }> =>
  apiClient.get('/income/summary', { params }).then((r) => r.data)
