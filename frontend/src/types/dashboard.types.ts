export interface DashboardStats {
  total_buildings: number
  total_members: number
  occupied_flats: number
  vacant_flats: number
  pending_maintenance_amount: number
  monthly_income: number
  monthly_expenses: number
  overdue_count: number
  open_complaints: number
  active_staff: number
}

export interface MonthlyFinancialData {
  month: string
  income: number
  expenses: number
}

export interface ComplaintStatusData {
  open: number
  in_progress: number
  resolved: number
  closed: number
}

export interface MaintenanceDue {
  id: string
  member_name: string
  flat_number: string
  building_name: string
  amount: number
  due_date: string
  days_overdue: number
  status: string
}

export interface RecentActivity {
  id: string
  action: string
  description: string
  user: string
  timestamp: string
  type: string
}

export interface DashboardData {
  stats: DashboardStats
  monthly_financials: MonthlyFinancialData[]
  complaint_status: ComplaintStatusData
  maintenance_dues: MaintenanceDue[]
  recent_activities: RecentActivity[]
}
