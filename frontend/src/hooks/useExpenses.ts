import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  getExpensesApi,
  getExpenseApi,
  createExpenseApi,
  updateExpenseApi,
  deleteExpenseApi,
  approveExpenseApi,
  rejectExpenseApi,
} from '@/api/expenseApi'
import type { ExpenseCreateRequest, ExpenseUpdateRequest, ExpenseQueryParams } from '@/types/expense.types'

export const useExpenses = (params?: ExpenseQueryParams) => {
  return useQuery({
    queryKey: ['expenses', params],
    queryFn: () => getExpensesApi(params),
  })
}

export const useExpense = (id: string) => {
  return useQuery({
    queryKey: ['expenses', id],
    queryFn: () => getExpenseApi(id),
    enabled: !!id,
  })
}

export const useCreateExpense = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: ExpenseCreateRequest) => createExpenseApi(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['expenses'] })
      toast.success('Expense added successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to add expense')
    },
  })
}

export const useUpdateExpense = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: ExpenseUpdateRequest }) =>
      updateExpenseApi(id, data),
    onSuccess: (_, { id }) => {
      queryClient.invalidateQueries({ queryKey: ['expenses'] })
      queryClient.invalidateQueries({ queryKey: ['expenses', id] })
      toast.success('Expense updated successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to update expense')
    },
  })
}

export const useDeleteExpense = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => deleteExpenseApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['expenses'] })
      toast.success('Expense deleted successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to delete expense')
    },
  })
}

export const useApproveExpense = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => approveExpenseApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['expenses'] })
      toast.success('Expense approved')
    },
    onError: () => {
      toast.error('Failed to approve expense')
    },
  })
}

export const useRejectExpense = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, reason }: { id: string; reason: string }) => rejectExpenseApi(id, reason),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['expenses'] })
      toast.success('Expense rejected')
    },
    onError: () => {
      toast.error('Failed to reject expense')
    },
  })
}
