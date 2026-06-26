import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  getMembersApi,
  getMemberApi,
  createMemberApi,
  updateMemberApi,
  deleteMemberApi,
  exportMembersApi,
} from '@/api/memberApi'
import type { MemberCreateRequest, MemberUpdateRequest } from '@/types/member.types'
import type { QueryParams } from '@/types/common.types'
import { downloadFile } from '@/utils/exportHelpers'

export const useMembers = (params?: QueryParams) => {
  return useQuery({
    queryKey: ['members', params],
    queryFn: () => getMembersApi(params),
  })
}

export const useMember = (id: string) => {
  return useQuery({
    queryKey: ['members', id],
    queryFn: () => getMemberApi(id),
    enabled: !!id,
  })
}

export const useCreateMember = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: MemberCreateRequest) => createMemberApi(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['members'] })
      toast.success('Member created successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to create member')
    },
  })
}

export const useUpdateMember = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: MemberUpdateRequest }) =>
      updateMemberApi(id, data),
    onSuccess: (_, { id }) => {
      queryClient.invalidateQueries({ queryKey: ['members'] })
      queryClient.invalidateQueries({ queryKey: ['members', id] })
      toast.success('Member updated successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to update member')
    },
  })
}

export const useDeleteMember = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => deleteMemberApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['members'] })
      toast.success('Member deleted successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to delete member')
    },
  })
}

export const useExportMembers = () => {
  return useMutation({
    mutationFn: (params?: QueryParams) => exportMembersApi(params),
    onSuccess: (blob) => {
      downloadFile(blob, 'members-export.xlsx')
      toast.success('Members exported successfully')
    },
    onError: () => {
      toast.error('Failed to export members')
    },
  })
}
