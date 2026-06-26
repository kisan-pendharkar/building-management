import { apiClient } from './axiosInstance'
import { PaginatedResponse, QueryParams } from '@/types/common.types'
import { Building, BuildingCreateRequest, BuildingUpdateRequest, BuildingStats } from '@/types/building.types'

export const getBuildingsApi = (params?: QueryParams): Promise<PaginatedResponse<Building>> =>
  apiClient.get('/buildings', { params }).then((r) => r.data)

export const getBuildingApi = (id: string): Promise<Building> =>
  apiClient.get(`/buildings/${id}`).then((r) => r.data)

export const createBuildingApi = (data: BuildingCreateRequest): Promise<Building> =>
  apiClient.post('/buildings', data).then((r) => r.data)

export const updateBuildingApi = (id: string, data: BuildingUpdateRequest): Promise<Building> =>
  apiClient.patch(`/buildings/${id}`, data).then((r) => r.data)

export const deleteBuildingApi = (id: string): Promise<void> =>
  apiClient.delete(`/buildings/${id}`).then((r) => r.data)

export const getBuildingStatsApi = (id: string): Promise<BuildingStats> =>
  apiClient.get(`/buildings/${id}/stats`).then((r) => r.data)
