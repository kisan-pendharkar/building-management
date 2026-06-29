import { apiClient } from './axiosInstance'

export interface ReportParams {
  building_id?: string
  start_date: string
  end_date: string
}

export interface FinancialReport {
  total_income: number
  total_expenses: number
  net_balance: number
  monthly_data: Array<{ month: string; income: number; expenses: number }>
  income_by_category: Record<string, number>
  expenses_by_category: Record<string, number>
}

export interface MaintenanceReport {
  total_billed: number
  total_collected: number
  collection_rate: number
  pending_count: number
  overdue_count: number
  monthly_data: Array<{ month: string; billed: number; collected: number }>
}

export interface OccupancyReport {
  total_flats: number
  occupied_flats: number
  vacant_flats: number
  occupancy_rate: number
  building_wise: Array<{ building: string; total: number; occupied: number; vacant: number }>
}

export interface ComplaintReport {
  total_complaints: number
  resolved_count: number
  open_count: number
  avg_resolution_days: number
  by_category: Record<string, number>
  by_priority: Record<string, number>
  by_status: Record<string, number>
}

export const getFinancialReportApi = (params: ReportParams): Promise<FinancialReport> =>
  apiClient.get('/reports/financial', { params }).then((r) => r.data)

export const getMaintenanceReportApi = (params: ReportParams): Promise<MaintenanceReport> =>
  apiClient.get('/reports/maintenance', { params }).then((r) => r.data)

export const getOccupancyReportApi = (params: ReportParams): Promise<OccupancyReport> =>
  apiClient.get('/reports/occupancy', { params }).then((r) => r.data)

export const getComplaintReportApi = (params: ReportParams): Promise<ComplaintReport> =>
  apiClient.get('/reports/complaints', { params }).then((r) => r.data)

export const exportReportApi = (
  reportType: string,
  format: 'pdf' | 'excel' | 'csv',
  params: ReportParams,
): Promise<Blob> =>
  apiClient
    .get(`/reports/${reportType}/export`, {
      params: { ...params, format },
      responseType: 'blob',
    })
    .then((r) => r.data)

export const getAuditLogsApi = (params?: {
  page?: number
  page_size?: number
  user_id?: string
  action?: string
  resource_type?: string
  start_date?: string
  end_date?: string
}): Promise<{
  items: Array<{
    id: string
    user: string
    user_id: string
    action: string
    resource_type: string
    resource_id: string
    ip_address: string
    status: string
    details: Record<string, unknown>
    created_at: string
  }>
  total: number
  page: number
  page_size: number
  total_pages: number
}> =>
  apiClient.get('/audit-logs', { params }).then((r) => r.data)
