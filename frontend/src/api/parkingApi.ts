import { apiClient } from './axiosInstance'
import { PaginatedResponse } from '@/types/common.types'
import {
  ParkingSlot,
  ParkingAllocation,
  ParkingAllocationRequest,
  ParkingQueryParams,
} from '@/types/parking.types'

export const getParkingSlotsApi = (params?: ParkingQueryParams): Promise<PaginatedResponse<ParkingSlot>> =>
  apiClient.get('/parking/slots', { params }).then((r) => r.data)

export const getParkingSlotApi = (id: string): Promise<ParkingSlot> =>
  apiClient.get(`/parking/slots/${id}`).then((r) => r.data)

export const getParkingAllocationsApi = (params?: ParkingQueryParams): Promise<PaginatedResponse<ParkingAllocation>> =>
  apiClient.get('/parking/allocations', { params }).then((r) => r.data)

export const allocateParkingApi = (data: ParkingAllocationRequest): Promise<ParkingAllocation> =>
  apiClient.post('/parking/allocations', data).then((r) => r.data)

export const deallocateParkingApi = (id: string): Promise<void> =>
  apiClient.delete(`/parking/allocations/${id}`).then((r) => r.data)

export const getParkingSummaryApi = (buildingId: string): Promise<{
  total: number
  available: number
  occupied: number
  by_type: Record<string, { total: number; available: number }>
}> =>
  apiClient.get(`/parking/summary`, { params: { building_id: buildingId } }).then((r) => r.data)
