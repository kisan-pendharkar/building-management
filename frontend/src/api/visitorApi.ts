import { apiClient } from './axiosInstance'
import { PaginatedResponse } from '@/types/common.types'
import { Visitor, VisitorCheckInRequest, VisitorQueryParams } from '@/types/visitor.types'

export const getVisitorsApi = (params?: VisitorQueryParams): Promise<PaginatedResponse<Visitor>> =>
  apiClient.get('/visitors', { params }).then((r) => r.data)

export const getVisitorApi = (id: string): Promise<Visitor> =>
  apiClient.get(`/visitors/${id}`).then((r) => r.data)

export const checkInVisitorApi = (data: VisitorCheckInRequest): Promise<Visitor> =>
  apiClient.post('/visitors/check-in', data).then((r) => r.data)

export const checkOutVisitorApi = (id: string): Promise<Visitor> =>
  apiClient.post(`/visitors/${id}/check-out`).then((r) => r.data)

export const deleteVisitorApi = (id: string): Promise<void> =>
  apiClient.delete(`/visitors/${id}`).then((r) => r.data)

export const getActiveVisitorsApi = (): Promise<Visitor[]> =>
  apiClient.get('/visitors/active').then((r) => r.data)
