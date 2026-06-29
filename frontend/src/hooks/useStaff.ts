import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { getStaffApi, getStaffMemberApi, createStaffApi, updateStaffApi, deleteStaffApi } from '@/api/staffApi'
import type { StaffCreateRequest, StaffUpdateRequest, StaffQueryParams } from '@/types/staff.types'

export const useStaff = (params?: StaffQueryParams) => {
  return useQuery({
    queryKey: ['staff', params],
    queryFn: () => getStaffApi(params),
  })
}

export const useStaffMember = (id: string) => {
  return useQuery({
    queryKey: ['staff', id],
    queryFn: () => getStaffMemberApi(id),
    enabled: !!id,
  })
}

export const useCreateStaff = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: StaffCreateRequest) => createStaffApi(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['staff'] })
      toast.success('Staff member added successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to add staff member')
    },
  })
}

export const useUpdateStaff = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: StaffUpdateRequest }) =>
      updateStaffApi(id, data),
    onSuccess: (_, { id }) => {
      queryClient.invalidateQueries({ queryKey: ['staff'] })
      queryClient.invalidateQueries({ queryKey: ['staff', id] })
      toast.success('Staff member updated successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to update staff member')
    },
  })
}

export const useDeleteStaff = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => deleteStaffApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['staff'] })
      toast.success('Staff member removed')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to remove staff member')
    },
  })
}
