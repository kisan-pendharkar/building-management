import { useLocation, Link } from 'react-router-dom'
import { Box, Breadcrumbs, Typography, Stack } from '@mui/material'
import NavigateNextIcon from '@mui/icons-material/NavigateNext'
import HomeIcon from '@mui/icons-material/Home'

interface PageHeaderProps {
  title: string
  subtitle?: string
  actions?: React.ReactNode
}

const routeNameMap: Record<string, string> = {
  dashboard: 'Dashboard',
  buildings: 'Buildings',
  members: 'Members',
  maintenance: 'Maintenance',
  expenses: 'Expenses',
  income: 'Income',
  complaints: 'Complaints',
  notices: 'Notices',
  staff: 'Staff',
  visitors: 'Visitors',
  parking: 'Parking',
  notifications: 'Notifications',
  reports: 'Reports',
  'audit-logs': 'Audit Logs',
  profile: 'Profile',
  new: 'New',
  edit: 'Edit',
  flats: 'Flats',
}

const PageHeader = ({ title, subtitle, actions }: PageHeaderProps) => {
  const location = useLocation()
  const pathnames = location.pathname.split('/').filter(Boolean)

  const breadcrumbs = pathnames.map((segment, index) => {
    const routeTo = `/${pathnames.slice(0, index + 1).join('/')}`
    const isLast = index === pathnames.length - 1
    const label = routeNameMap[segment] || decodeURIComponent(segment)

    if (isLast) {
      return (
        <Typography key={routeTo} color="text.primary" variant="body2" fontWeight={500}>
          {label}
        </Typography>
      )
    }

    return (
      <Link
        key={routeTo}
        to={routeTo}
        style={{ textDecoration: 'none' }}
      >
        <Typography
          variant="body2"
          color="text.secondary"
          sx={{ '&:hover': { color: 'primary.main' } }}
        >
          {label}
        </Typography>
      </Link>
    )
  })

  return (
    <Box sx={{ mb: 3 }}>
      <Breadcrumbs
        separator={<NavigateNextIcon fontSize="small" />}
        aria-label="breadcrumb"
        sx={{ mb: 1 }}
      >
        <Link to="/dashboard" style={{ textDecoration: 'none', display: 'flex', alignItems: 'center' }}>
          <HomeIcon fontSize="small" sx={{ color: 'text.secondary', '&:hover': { color: 'primary.main' } }} />
        </Link>
        {breadcrumbs}
      </Breadcrumbs>

      <Stack
        direction={{ xs: 'column', sm: 'row' }}
        justifyContent="space-between"
        alignItems={{ xs: 'flex-start', sm: 'center' }}
        spacing={2}
      >
        <Box>
          <Typography variant="h5" fontWeight={700} color="text.primary">
            {title}
          </Typography>
          {subtitle && (
            <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
              {subtitle}
            </Typography>
          )}
        </Box>
        {actions && (
          <Stack direction="row" spacing={1} flexWrap="wrap">
            {actions}
          </Stack>
        )}
      </Stack>
    </Box>
  )
}

export default PageHeader
