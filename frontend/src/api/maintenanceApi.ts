import { apiClient } from './axiosInstance'
import { PaginatedResponse } from '@/types/common.types'
import {
  MaintenanceBill,
  MaintenanceBillCreateRequest,
  BulkGenerateRequest,
  PaymentRequest,
  MaintenanceQueryParams,
} from '@/types/maintenance.types'

export const getMaintenanceBillsApi = (params?: MaintenanceQueryParams): Promise<PaginatedResponse<MaintenanceBill>> =>
  apiClient.get('/maintenance', { params }).then((r) => r.data)

export const getMaintenanceBillApi = (id: string): Promise<MaintenanceBill> =>
  apiClient.get(`/maintenance/${id}`).then((r) => r.data)

export const createMaintenanceBillApi = (data: MaintenanceBillCreateRequest): Promise<MaintenanceBill> =>
  apiClient.post('/maintenance', data).then((r) => r.data)

export const bulkGenerateMaintenanceBillsApi = (data: BulkGenerateRequest): Promise<{ count: number; message: string }> =>
  apiClient.post('/maintenance/bulk-generate', data).then((r) => r.data)

export const recordPaymentApi = (id: string, data: PaymentRequest): Promise<MaintenanceBill> =>
  apiClient.post(`/maintenance/${id}/pay`, data).then((r) => r.data)

export const deleteMaintenanceBillApi = (id: string): Promise<void> =>
  apiClient.delete(`/maintenance/${id}`).then((r) => r.data)

export const downloadReceiptApi = (id: string): Promise<Blob> =>
  apiClient
    .get(`/maintenance/${id}/receipt`, { responseType: 'blob' })
    .then((r) => r.data)

export const sendReminderApi = (id: string): Promise<{ message: string }> =>
  apiClient.post(`/maintenance/${id}/send-reminder`).then((r) => r.data)
