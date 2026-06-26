import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  getVisitorsApi,
  checkInVisitorApi,
  checkOutVisitorApi,
  deleteVisitorApi,
  getActiveVisitorsApi,
} from '@/api/visitorApi'
import type { VisitorCheckInRequest, VisitorQueryParams } from '@/types/visitor.types'

export const useVisitors = (params?: VisitorQueryParams) => {
  return useQuery({
    queryKey: ['visitors', params],
    queryFn: () => getVisitorsApi(params),
  })
}

export const useActiveVisitors = () => {
  return useQuery({
    queryKey: ['visitors', 'active'],
    queryFn: getActiveVisitorsApi,
    refetchInterval: 60000,
  })
}

export const useCheckInVisitor = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: VisitorCheckInRequest) => checkInVisitorApi(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['visitors'] })
      toast.success('Visitor checked in successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to check in visitor')
    },
  })
}

export const useCheckOutVisitor = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => checkOutVisitorApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['visitors'] })
      toast.success('Visitor checked out successfully')
    },
    onError: () => {
      toast.error('Failed to check out visitor')
    },
  })
}

export const useDeleteVisitor = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => deleteVisitorApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['visitors'] })
      toast.success('Visitor record deleted')
    },
    onError: () => {
      toast.error('Failed to delete visitor record')
    },
  })
}
