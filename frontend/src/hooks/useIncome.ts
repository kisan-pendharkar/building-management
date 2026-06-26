import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { getIncomesApi, getIncomeApi, createIncomeApi, updateIncomeApi, deleteIncomeApi } from '@/api/incomeApi'
import type { IncomeCreateRequest, IncomeQueryParams } from '@/types/income.types'

export const useIncomes = (params?: IncomeQueryParams) => {
  return useQuery({
    queryKey: ['income', params],
    queryFn: () => getIncomesApi(params),
  })
}

export const useIncome = (id: string) => {
  return useQuery({
    queryKey: ['income', id],
    queryFn: () => getIncomeApi(id),
    enabled: !!id,
  })
}

export const useCreateIncome = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: IncomeCreateRequest) => createIncomeApi(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['income'] })
      toast.success('Income record added successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to add income')
    },
  })
}

export const useUpdateIncome = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<IncomeCreateRequest> }) =>
      updateIncomeApi(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['income'] })
      toast.success('Income updated successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to update income')
    },
  })
}

export const useDeleteIncome = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => deleteIncomeApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['income'] })
      toast.success('Income deleted successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to delete income')
    },
  })
}
