import { useQuery } from '@tanstack/react-query'
import { getDashboardDataApi, getDashboardStatsApi } from '@/api/dashboardApi'

export const useDashboard = (buildingId?: string) => {
  return useQuery({
    queryKey: ['dashboard', buildingId],
    queryFn: () => getDashboardDataApi(buildingId),
    refetchInterval: 5 * 60 * 1000,
  })
}

export const useDashboardStats = (buildingId?: string) => {
  return useQuery({
    queryKey: ['dashboard', 'stats', buildingId],
    queryFn: () => getDashboardStatsApi(buildingId),
    refetchInterval: 5 * 60 * 1000,
  })
}
