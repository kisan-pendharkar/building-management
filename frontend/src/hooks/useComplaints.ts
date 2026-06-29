import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  getComplaintsApi,
  getComplaintApi,
  createComplaintApi,
  updateComplaintApi,
  deleteComplaintApi,
  assignComplaintApi,
} from '@/api/complaintApi'
import type { ComplaintCreateRequest, ComplaintUpdateRequest, ComplaintQueryParams } from '@/types/complaint.types'

export const useComplaints = (params?: ComplaintQueryParams) => {
  return useQuery({
    queryKey: ['complaints', params],
    queryFn: () => getComplaintsApi(params),
  })
}

export const useComplaint = (id: string) => {
  return useQuery({
    queryKey: ['complaints', id],
    queryFn: () => getComplaintApi(id),
    enabled: !!id,
  })
}

export const useCreateComplaint = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: ComplaintCreateRequest) => createComplaintApi(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['complaints'] })
      toast.success('Complaint raised successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to raise complaint')
    },
  })
}

export const useUpdateComplaint = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: ComplaintUpdateRequest }) =>
      updateComplaintApi(id, data),
    onSuccess: (_, { id }) => {
      queryClient.invalidateQueries({ queryKey: ['complaints'] })
      queryClient.invalidateQueries({ queryKey: ['complaints', id] })
      toast.success('Complaint updated successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to update complaint')
    },
  })
}

export const useDeleteComplaint = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => deleteComplaintApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['complaints'] })
      toast.success('Complaint deleted')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to delete complaint')
    },
  })
}

export const useAssignComplaint = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, staffId }: { id: string; staffId: string }) =>
      assignComplaintApi(id, staffId),
    onSuccess: (_, { id }) => {
      queryClient.invalidateQueries({ queryKey: ['complaints', id] })
      toast.success('Complaint assigned successfully')
    },
    onError: () => {
      toast.error('Failed to assign complaint')
    },
  })
}
