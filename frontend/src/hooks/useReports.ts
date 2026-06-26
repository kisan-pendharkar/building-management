import { useQuery, useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  getFinancialReportApi,
  getMaintenanceReportApi,
  getOccupancyReportApi,
  getComplaintReportApi,
  exportReportApi,
  getAuditLogsApi,
  type ReportParams,
} from '@/api/reportApi'
import { downloadFile } from '@/utils/exportHelpers'

export const useFinancialReport = (params: ReportParams) => {
  return useQuery({
    queryKey: ['reports', 'financial', params],
    queryFn: () => getFinancialReportApi(params),
    enabled: !!params.start_date && !!params.end_date,
  })
}

export const useMaintenanceReport = (params: ReportParams) => {
  return useQuery({
    queryKey: ['reports', 'maintenance', params],
    queryFn: () => getMaintenanceReportApi(params),
    enabled: !!params.start_date && !!params.end_date,
  })
}

export const useOccupancyReport = (params: ReportParams) => {
  return useQuery({
    queryKey: ['reports', 'occupancy', params],
    queryFn: () => getOccupancyReportApi(params),
    enabled: !!params.start_date && !!params.end_date,
  })
}

export const useComplaintReport = (params: ReportParams) => {
  return useQuery({
    queryKey: ['reports', 'complaints', params],
    queryFn: () => getComplaintReportApi(params),
    enabled: !!params.start_date && !!params.end_date,
  })
}

export const useExportReport = () => {
  return useMutation({
    mutationFn: ({
      reportType,
      format,
      params,
    }: {
      reportType: string
      format: 'pdf' | 'excel' | 'csv'
      params: ReportParams
    }) => exportReportApi(reportType, format, params),
    onSuccess: (blob, { reportType, format }) => {
      const extensions: Record<string, string> = { pdf: 'pdf', excel: 'xlsx', csv: 'csv' }
      downloadFile(blob, `${reportType}-report.${extensions[format]}`)
      toast.success('Report exported successfully')
    },
    onError: () => {
      toast.error('Failed to export report')
    },
  })
}

export const useAuditLogs = (params?: Parameters<typeof getAuditLogsApi>[0]) => {
  return useQuery({
    queryKey: ['audit-logs', params],
    queryFn: () => getAuditLogsApi(params),
  })
}
