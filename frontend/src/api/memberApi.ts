import { apiClient } from './axiosInstance'
import { PaginatedResponse, QueryParams } from '@/types/common.types'
import { Member, MemberCreateRequest, MemberUpdateRequest } from '@/types/member.types'

export const getMembersApi = (params?: QueryParams): Promise<PaginatedResponse<Member>> =>
  apiClient.get('/members', { params }).then((r) => r.data)

export const getMemberApi = (id: string): Promise<Member> =>
  apiClient.get(`/members/${id}`).then((r) => r.data)

export const createMemberApi = (data: MemberCreateRequest): Promise<Member> =>
  apiClient.post('/members', data).then((r) => r.data)

export const updateMemberApi = (id: string, data: MemberUpdateRequest): Promise<Member> =>
  apiClient.patch(`/members/${id}`, data).then((r) => r.data)

export const deleteMemberApi = (id: string): Promise<void> =>
  apiClient.delete(`/members/${id}`).then((r) => r.data)

export const uploadMemberDocumentApi = (id: string, file: File, docType: string): Promise<Member> => {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('doc_type', docType)
  return apiClient
    .post(`/members/${id}/documents`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    .then((r) => r.data)
}

export const exportMembersApi = (params?: QueryParams): Promise<Blob> =>
  apiClient
    .get('/members/export', {
      params,
      responseType: 'blob',
    })
    .then((r) => r.data)
