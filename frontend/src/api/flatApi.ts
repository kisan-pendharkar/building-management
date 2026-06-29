import { apiClient } from './axiosInstance'
import { PaginatedResponse, QueryParams } from '@/types/common.types'
import { Flat, FlatCreateRequest, FlatUpdateRequest } from '@/types/flat.types'

export const getFlatsApi = (buildingId: string, params?: QueryParams): Promise<PaginatedResponse<Flat>> =>
  apiClient.get(`/buildings/${buildingId}/flats`, { params }).then((r) => r.data)

export const getFlatApi = (buildingId: string, flatId: string): Promise<Flat> =>
  apiClient.get(`/buildings/${buildingId}/flats/${flatId}`).then((r) => r.data)

export const createFlatApi = (buildingId: string, data: FlatCreateRequest): Promise<Flat> =>
  apiClient.post(`/buildings/${buildingId}/flats`, data).then((r) => r.data)

export const updateFlatApi = (buildingId: string, flatId: string, data: FlatUpdateRequest): Promise<Flat> =>
  apiClient.patch(`/buildings/${buildingId}/flats/${flatId}`, data).then((r) => r.data)

export const deleteFlatApi = (buildingId: string, flatId: string): Promise<void> =>
  apiClient.delete(`/buildings/${buildingId}/flats/${flatId}`).then((r) => r.data)

export const getAllFlatsApi = (params?: QueryParams): Promise<PaginatedResponse<Flat>> =>
  apiClient.get('/flats', { params }).then((r) => r.data)
