import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  getFlatsApi,
  getFlatApi,
  createFlatApi,
  updateFlatApi,
  deleteFlatApi,
  getAllFlatsApi,
} from '@/api/flatApi'
import type { FlatCreateRequest, FlatUpdateRequest } from '@/types/flat.types'
import type { QueryParams } from '@/types/common.types'

export const useFlats = (buildingId: string, params?: QueryParams) => {
  return useQuery({
    queryKey: ['flats', buildingId, params],
    queryFn: () => getFlatsApi(buildingId, params),
    enabled: !!buildingId,
  })
}

export const useAllFlats = (params?: QueryParams) => {
  return useQuery({
    queryKey: ['flats', 'all', params],
    queryFn: () => getAllFlatsApi(params),
  })
}

export const useFlat = (buildingId: string, flatId: string) => {
  return useQuery({
    queryKey: ['flats', buildingId, flatId],
    queryFn: () => getFlatApi(buildingId, flatId),
    enabled: !!buildingId && !!flatId,
  })
}

export const useCreateFlat = (buildingId: string) => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: FlatCreateRequest) => createFlatApi(buildingId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['flats', buildingId] })
      toast.success('Flat created successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to create flat')
    },
  })
}

export const useUpdateFlat = (buildingId: string) => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ flatId, data }: { flatId: string; data: FlatUpdateRequest }) =>
      updateFlatApi(buildingId, flatId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['flats', buildingId] })
      toast.success('Flat updated successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to update flat')
    },
  })
}

export const useDeleteFlat = (buildingId: string) => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (flatId: string) => deleteFlatApi(buildingId, flatId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['flats', buildingId] })
      toast.success('Flat deleted successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to delete flat')
    },
  })
}
