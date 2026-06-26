import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  getBuildingsApi,
  getBuildingApi,
  createBuildingApi,
  updateBuildingApi,
  deleteBuildingApi,
  getBuildingStatsApi,
} from '@/api/buildingApi'
import type { BuildingCreateRequest, BuildingUpdateRequest } from '@/types/building.types'
import type { QueryParams } from '@/types/common.types'

export const useBuildings = (params?: QueryParams) => {
  return useQuery({
    queryKey: ['buildings', params],
    queryFn: () => getBuildingsApi(params),
  })
}

export const useBuilding = (id: string) => {
  return useQuery({
    queryKey: ['buildings', id],
    queryFn: () => getBuildingApi(id),
    enabled: !!id,
  })
}

export const useBuildingStats = (id: string) => {
  return useQuery({
    queryKey: ['buildings', id, 'stats'],
    queryFn: () => getBuildingStatsApi(id),
    enabled: !!id,
  })
}

export const useCreateBuilding = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: BuildingCreateRequest) => createBuildingApi(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['buildings'] })
      toast.success('Building created successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to create building')
    },
  })
}

export const useUpdateBuilding = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: BuildingUpdateRequest }) =>
      updateBuildingApi(id, data),
    onSuccess: (_, { id }) => {
      queryClient.invalidateQueries({ queryKey: ['buildings'] })
      queryClient.invalidateQueries({ queryKey: ['buildings', id] })
      toast.success('Building updated successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to update building')
    },
  })
}

export const useDeleteBuilding = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => deleteBuildingApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['buildings'] })
      toast.success('Building deleted successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to delete building')
    },
  })
}
