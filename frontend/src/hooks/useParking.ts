import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  getParkingSlotsApi,
  getParkingAllocationsApi,
  allocateParkingApi,
  deallocateParkingApi,
  getParkingSummaryApi,
} from '@/api/parkingApi'
import type { ParkingAllocationRequest, ParkingQueryParams } from '@/types/parking.types'

export const useParkingSlots = (params?: ParkingQueryParams) => {
  return useQuery({
    queryKey: ['parking', 'slots', params],
    queryFn: () => getParkingSlotsApi(params),
  })
}

export const useParkingAllocations = (params?: ParkingQueryParams) => {
  return useQuery({
    queryKey: ['parking', 'allocations', params],
    queryFn: () => getParkingAllocationsApi(params),
  })
}

export const useParkingSummary = (buildingId: string) => {
  return useQuery({
    queryKey: ['parking', 'summary', buildingId],
    queryFn: () => getParkingSummaryApi(buildingId),
    enabled: !!buildingId,
  })
}

export const useAllocateParking = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: ParkingAllocationRequest) => allocateParkingApi(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['parking'] })
      toast.success('Parking allocated successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to allocate parking')
    },
  })
}

export const useDeallocateParking = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => deallocateParkingApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['parking'] })
      toast.success('Parking deallocated successfully')
    },
    onError: () => {
      toast.error('Failed to deallocate parking')
    },
  })
}
