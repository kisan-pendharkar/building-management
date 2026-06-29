import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  getMaintenanceBillsApi,
  getMaintenanceBillApi,
  createMaintenanceBillApi,
  bulkGenerateMaintenanceBillsApi,
  recordPaymentApi,
  deleteMaintenanceBillApi,
  downloadReceiptApi,
  sendReminderApi,
} from '@/api/maintenanceApi'
import type {
  MaintenanceBillCreateRequest,
  BulkGenerateRequest,
  PaymentRequest,
  MaintenanceQueryParams,
} from '@/types/maintenance.types'
import { downloadFile } from '@/utils/exportHelpers'

export const useMaintenanceBills = (params?: MaintenanceQueryParams) => {
  return useQuery({
    queryKey: ['maintenance', params],
    queryFn: () => getMaintenanceBillsApi(params),
  })
}

export const useMaintenanceBill = (id: string) => {
  return useQuery({
    queryKey: ['maintenance', id],
    queryFn: () => getMaintenanceBillApi(id),
    enabled: !!id,
  })
}

export const useCreateMaintenanceBill = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: MaintenanceBillCreateRequest) => createMaintenanceBillApi(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['maintenance'] })
      toast.success('Maintenance bill created')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to create bill')
    },
  })
}

export const useBulkGenerateBills = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: BulkGenerateRequest) => bulkGenerateMaintenanceBillsApi(data),
    onSuccess: (result) => {
      queryClient.invalidateQueries({ queryKey: ['maintenance'] })
      toast.success(`${result.count} bills generated successfully`)
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to generate bills')
    },
  })
}

export const useRecordPayment = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: PaymentRequest }) =>
      recordPaymentApi(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['maintenance'] })
      toast.success('Payment recorded successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to record payment')
    },
  })
}

export const useDeleteMaintenanceBill = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => deleteMaintenanceBillApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['maintenance'] })
      toast.success('Bill deleted successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to delete bill')
    },
  })
}

export const useDownloadReceipt = () => {
  return useMutation({
    mutationFn: (id: string) => downloadReceiptApi(id),
    onSuccess: (blob) => {
      downloadFile(blob, `receipt-${Date.now()}.pdf`)
    },
    onError: () => {
      toast.error('Failed to download receipt')
    },
  })
}

export const useSendReminder = () => {
  return useMutation({
    mutationFn: (id: string) => sendReminderApi(id),
    onSuccess: () => {
      toast.success('Reminder sent successfully')
    },
    onError: () => {
      toast.error('Failed to send reminder')
    },
  })
}
