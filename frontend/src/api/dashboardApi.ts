import { apiClient } from './axiosInstance'
import { DashboardData, DashboardStats } from '@/types/dashboard.types'

export const getDashboardDataApi = (buildingId?: string): Promise<DashboardData> =>
  apiClient.get('/dashboard', { params: buildingId ? { building_id: buildingId } : {} }).then((r) => r.data)

export const getDashboardStatsApi = (buildingId?: string): Promise<DashboardStats> =>
  apiClient.get('/dashboard/stats', { params: buildingId ? { building_id: buildingId } : {} }).then((r) => r.data)
