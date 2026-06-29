import { apiClient } from './axiosInstance'
import { PaginatedResponse } from '@/types/common.types'
import {
  Complaint,
  ComplaintCreateRequest,
  ComplaintUpdateRequest,
  ComplaintQueryParams,
} from '@/types/complaint.types'

export const getComplaintsApi = (params?: ComplaintQueryParams): Promise<PaginatedResponse<Complaint>> =>
  apiClient.get('/complaints', { params }).then((r) => r.data)

export const getComplaintApi = (id: string): Promise<Complaint> =>
  apiClient.get(`/complaints/${id}`).then((r) => r.data)

export const createComplaintApi = (data: ComplaintCreateRequest): Promise<Complaint> =>
  apiClient.post('/complaints', data).then((r) => r.data)

export const updateComplaintApi = (id: string, data: ComplaintUpdateRequest): Promise<Complaint> =>
  apiClient.patch(`/complaints/${id}`, data).then((r) => r.data)

export const deleteComplaintApi = (id: string): Promise<void> =>
  apiClient.delete(`/complaints/${id}`).then((r) => r.data)

export const uploadComplaintImageApi = (id: string, file: File): Promise<Complaint> => {
  const formData = new FormData()
  formData.append('image', file)
  return apiClient
    .post(`/complaints/${id}/images`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    .then((r) => r.data)
}

export const assignComplaintApi = (id: string, staffId: string): Promise<Complaint> =>
  apiClient.post(`/complaints/${id}/assign`, { staff_id: staffId }).then((r) => r.data)
