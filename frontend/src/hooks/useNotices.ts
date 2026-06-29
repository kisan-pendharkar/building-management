import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  getNoticesApi,
  getNoticeApi,
  createNoticeApi,
  updateNoticeApi,
  deleteNoticeApi,
  publishNoticeApi,
  unpublishNoticeApi,
} from '@/api/noticeApi'
import type { NoticeCreateRequest, NoticeUpdateRequest, NoticeQueryParams } from '@/types/notice.types'

export const useNotices = (params?: NoticeQueryParams) => {
  return useQuery({
    queryKey: ['notices', params],
    queryFn: () => getNoticesApi(params),
  })
}

export const useNotice = (id: string) => {
  return useQuery({
    queryKey: ['notices', id],
    queryFn: () => getNoticeApi(id),
    enabled: !!id,
  })
}

export const useCreateNotice = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: NoticeCreateRequest) => createNoticeApi(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notices'] })
      toast.success('Notice created successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to create notice')
    },
  })
}

export const useUpdateNotice = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: NoticeUpdateRequest }) =>
      updateNoticeApi(id, data),
    onSuccess: (_, { id }) => {
      queryClient.invalidateQueries({ queryKey: ['notices'] })
      queryClient.invalidateQueries({ queryKey: ['notices', id] })
      toast.success('Notice updated successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to update notice')
    },
  })
}

export const useDeleteNotice = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => deleteNoticeApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notices'] })
      toast.success('Notice deleted successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to delete notice')
    },
  })
}

export const usePublishNotice = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => publishNoticeApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notices'] })
      toast.success('Notice published')
    },
    onError: () => toast.error('Failed to publish notice'),
  })
}

export const useUnpublishNotice = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => unpublishNoticeApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notices'] })
      toast.success('Notice unpublished')
    },
    onError: () => toast.error('Failed to unpublish notice'),
  })
}
