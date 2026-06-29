import { apiClient } from './axiosInstance'
import { PaginatedResponse } from '@/types/common.types'
import { Notice, NoticeCreateRequest, NoticeUpdateRequest, NoticeQueryParams } from '@/types/notice.types'

export const getNoticesApi = (params?: NoticeQueryParams): Promise<PaginatedResponse<Notice>> =>
  apiClient.get('/notices', { params }).then((r) => r.data)

export const getNoticeApi = (id: string): Promise<Notice> =>
  apiClient.get(`/notices/${id}`).then((r) => r.data)

export const createNoticeApi = (data: NoticeCreateRequest): Promise<Notice> =>
  apiClient.post('/notices', data).then((r) => r.data)

export const updateNoticeApi = (id: string, data: NoticeUpdateRequest): Promise<Notice> =>
  apiClient.patch(`/notices/${id}`, data).then((r) => r.data)

export const deleteNoticeApi = (id: string): Promise<void> =>
  apiClient.delete(`/notices/${id}`).then((r) => r.data)

export const publishNoticeApi = (id: string): Promise<Notice> =>
  apiClient.post(`/notices/${id}/publish`).then((r) => r.data)

export const unpublishNoticeApi = (id: string): Promise<Notice> =>
  apiClient.post(`/notices/${id}/unpublish`).then((r) => r.data)
