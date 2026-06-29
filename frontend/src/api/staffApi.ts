import { apiClient } from './axiosInstance'
import { PaginatedResponse } from '@/types/common.types'
import { Staff, StaffCreateRequest, StaffUpdateRequest, StaffQueryParams } from '@/types/staff.types'

export const getStaffApi = (params?: StaffQueryParams): Promise<PaginatedResponse<Staff>> =>
  apiClient.get('/staff', { params }).then((r) => r.data)

export const getStaffMemberApi = (id: string): Promise<Staff> =>
  apiClient.get(`/staff/${id}`).then((r) => r.data)

export const createStaffApi = (data: StaffCreateRequest): Promise<Staff> =>
  apiClient.post('/staff', data).then((r) => r.data)

export const updateStaffApi = (id: string, data: StaffUpdateRequest): Promise<Staff> =>
  apiClient.patch(`/staff/${id}`, data).then((r) => r.data)

export const deleteStaffApi = (id: string): Promise<void> =>
  apiClient.delete(`/staff/${id}`).then((r) => r.data)

export const uploadStaffPhotoApi = (id: string, file: File): Promise<Staff> => {
  const formData = new FormData()
  formData.append('photo', file)
  return apiClient
    .post(`/staff/${id}/photo`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    .then((r) => r.data)
}
