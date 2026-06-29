import { lazy, Suspense } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { ThemeProvider, CssBaseline } from '@mui/material'
import { Box, CircularProgress } from '@mui/material'
import { lightTheme, darkTheme } from '@/theme/theme'
import { useThemeStore } from '@/store/themeStore'
import PrivateRoute from '@/components/layout/PrivateRoute'
import AppLayout from '@/components/layout/AppLayout'

// Auth pages
const LoginPage = lazy(() => import('@/pages/auth/LoginPage'))
const ForgotPasswordPage = lazy(() => import('@/pages/auth/ForgotPasswordPage'))

// Dashboard
const DashboardPage = lazy(() => import('@/pages/dashboard/DashboardPage'))

// Buildings
const BuildingListPage = lazy(() => import('@/pages/buildings/BuildingListPage'))
const BuildingFormPage = lazy(() => import('@/pages/buildings/BuildingFormPage'))

// Members
const MemberListPage = lazy(() => import('@/pages/members/MemberListPage'))
const MemberFormPage = lazy(() => import('@/pages/members/MemberFormPage'))

// Maintenance
const MaintenanceListPage = lazy(() => import('@/pages/maintenance/MaintenanceListPage'))

// Expenses
const ExpenseListPage = lazy(() => import('@/pages/expenses/ExpenseListPage'))
const ExpenseFormPage = lazy(() => import('@/pages/expenses/ExpenseFormPage'))

// Income
const IncomeListPage = lazy(() => import('@/pages/income/IncomeListPage'))
const IncomeFormPage = lazy(() => import('@/pages/income/IncomeFormPage'))

// Complaints
const ComplaintListPage = lazy(() => import('@/pages/complaints/ComplaintListPage'))
const ComplaintDetailPage = lazy(() => import('@/pages/complaints/ComplaintDetailPage'))
const ComplaintFormPage = lazy(() => import('@/pages/complaints/ComplaintFormPage'))

// Notices
const NoticeListPage = lazy(() => import('@/pages/notices/NoticeListPage'))
const NoticeFormPage = lazy(() => import('@/pages/notices/NoticeFormPage'))

// Staff
const StaffListPage = lazy(() => import('@/pages/staff/StaffListPage'))
const StaffFormPage = lazy(() => import('@/pages/staff/StaffFormPage'))

// Visitors
const VisitorListPage = lazy(() => import('@/pages/visitors/VisitorListPage'))

// Parking
const ParkingPage = lazy(() => import('@/pages/parking/ParkingPage'))

// Notifications
const NotificationsPage = lazy(() => import('@/pages/notifications/NotificationsPage'))

// Reports
const ReportsPage = lazy(() => import('@/pages/reports/ReportsPage'))

// Audit Logs
const AuditLogPage = lazy(() => import('@/pages/audit/AuditLogPage'))

// Profile
const ProfilePage = lazy(() => import('@/pages/profile/ProfilePage'))

const LoadingFallback = () => (
  <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '200px' }}>
    <CircularProgress />
  </Box>
)

function App() {
  const { mode } = useThemeStore()
  const theme = mode === 'dark' ? darkTheme : lightTheme

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Suspense fallback={<LoadingFallback />}>
        <Routes>
          {/* Public routes */}
          <Route path="/login" element={<LoginPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />

          {/* Protected routes */}
          <Route element={<PrivateRoute />}>
            <Route element={<AppLayout />}>
              <Route path="/" element={<Navigate to="/dashboard" replace />} />
              <Route path="/dashboard" element={<DashboardPage />} />

              {/* Buildings */}
              <Route path="/buildings" element={<BuildingListPage />} />
              <Route path="/buildings/new" element={<BuildingFormPage />} />
              <Route path="/buildings/:id/edit" element={<BuildingFormPage />} />

              {/* Members */}
              <Route path="/members" element={<MemberListPage />} />
              <Route path="/members/new" element={<MemberFormPage />} />
              <Route path="/members/:id/edit" element={<MemberFormPage />} />

              {/* Maintenance */}
              <Route path="/maintenance" element={<MaintenanceListPage />} />

              {/* Expenses */}
              <Route path="/expenses" element={<ExpenseListPage />} />
              <Route path="/expenses/new" element={<ExpenseFormPage />} />
              <Route path="/expenses/:id/edit" element={<ExpenseFormPage />} />

              {/* Income */}
              <Route path="/income" element={<IncomeListPage />} />
              <Route path="/income/new" element={<IncomeFormPage />} />

              {/* Complaints */}
              <Route path="/complaints" element={<ComplaintListPage />} />
              <Route path="/complaints/new" element={<ComplaintFormPage />} />
              <Route path="/complaints/:id" element={<ComplaintDetailPage />} />

              {/* Notices */}
              <Route path="/notices" element={<NoticeListPage />} />
              <Route path="/notices/new" element={<NoticeFormPage />} />
              <Route path="/notices/:id/edit" element={<NoticeFormPage />} />

              {/* Staff */}
              <Route path="/staff" element={<StaffListPage />} />
              <Route path="/staff/new" element={<StaffFormPage />} />
              <Route path="/staff/:id/edit" element={<StaffFormPage />} />

              {/* Visitors */}
              <Route path="/visitors" element={<VisitorListPage />} />

              {/* Parking */}
              <Route path="/parking" element={<ParkingPage />} />

              {/* Notifications */}
              <Route path="/notifications" element={<NotificationsPage />} />

              {/* Reports */}
              <Route path="/reports" element={<ReportsPage />} />

              {/* Audit Logs */}
              <Route path="/audit-logs" element={<AuditLogPage />} />

              {/* Profile */}
              <Route path="/profile" element={<ProfilePage />} />

              {/* Catch-all redirect */}
              <Route path="*" element={<Navigate to="/dashboard" replace />} />
            </Route>
          </Route>
        </Routes>
      </Suspense>
    </ThemeProvider>
  )
}

export default App
