import { useLocation, useNavigate } from 'react-router-dom'
import {
  Box,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Typography,
  Divider,
  Tooltip,
} from '@mui/material'
import DashboardIcon from '@mui/icons-material/Dashboard'
import ApartmentIcon from '@mui/icons-material/Apartment'
import PeopleIcon from '@mui/icons-material/People'
import PaymentIcon from '@mui/icons-material/Payment'
import AccountBalanceWalletIcon from '@mui/icons-material/AccountBalanceWallet'
import AttachMoneyIcon from '@mui/icons-material/AttachMoney'
import ReportProblemIcon from '@mui/icons-material/ReportProblem'
import AnnouncementIcon from '@mui/icons-material/Announcement'
import BadgeIcon from '@mui/icons-material/Badge'
import PersonAddIcon from '@mui/icons-material/PersonAdd'
import LocalParkingIcon from '@mui/icons-material/LocalParking'
import NotificationsIcon from '@mui/icons-material/Notifications'
import AssessmentIcon from '@mui/icons-material/Assessment'
import HistoryIcon from '@mui/icons-material/History'
import { useAuthStore } from '@/store/authStore'
import { ROLES } from '@/utils/constants'

const drawerWidth = 240

interface NavItem {
  label: string
  path: string
  icon: React.ReactNode
  roles?: string[]
}

const navItems: NavItem[] = [
  { label: 'Dashboard', path: '/dashboard', icon: <DashboardIcon /> },
  { label: 'Buildings', path: '/buildings', icon: <ApartmentIcon /> },
  { label: 'Members', path: '/members', icon: <PeopleIcon /> },
  { label: 'Maintenance', path: '/maintenance', icon: <PaymentIcon /> },
  { label: 'Expenses', path: '/expenses', icon: <AccountBalanceWalletIcon /> },
  { label: 'Income', path: '/income', icon: <AttachMoneyIcon /> },
  { label: 'Complaints', path: '/complaints', icon: <ReportProblemIcon /> },
  { label: 'Notices', path: '/notices', icon: <AnnouncementIcon /> },
  { label: 'Staff', path: '/staff', icon: <BadgeIcon /> },
  { label: 'Visitors', path: '/visitors', icon: <PersonAddIcon /> },
  { label: 'Parking', path: '/parking', icon: <LocalParkingIcon /> },
  { label: 'Notifications', path: '/notifications', icon: <NotificationsIcon /> },
  { label: 'Reports', path: '/reports', icon: <AssessmentIcon /> },
  {
    label: 'Audit Logs',
    path: '/audit-logs',
    icon: <HistoryIcon />,
    roles: [ROLES.SUPERADMIN, ROLES.ADMIN],
  },
]

interface SidebarProps {
  open: boolean
}

const Sidebar = ({ open }: SidebarProps) => {
  const location = useLocation()
  const navigate = useNavigate()
  const { user } = useAuthStore()

  const isActive = (path: string) => {
    if (path === '/dashboard') return location.pathname === path
    return location.pathname.startsWith(path)
  }

  const filteredItems = navItems.filter((item) => {
    if (!item.roles) return true
    return user && item.roles.includes(user.role_name)
  })

  return (
    <Box
      sx={{
        width: drawerWidth,
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden',
      }}
    >
      <Box
        sx={{
          height: 64,
          display: 'flex',
          alignItems: 'center',
          px: 2,
          gap: 1,
        }}
      >
        <ApartmentIcon sx={{ fontSize: 28 }} />
        {open && (
          <Typography variant="h6" fontWeight={700} noWrap>
            Building MS
          </Typography>
        )}
      </Box>
      <Divider sx={{ opacity: 0.2 }} />
      <List sx={{ flex: 1, overflow: 'auto', py: 1 }}>
        {filteredItems.map((item) => {
          const active = isActive(item.path)
          return (
            <Tooltip
              key={item.path}
              title={!open ? item.label : ''}
              placement="right"
              arrow
            >
              <ListItemButton
                onClick={() => navigate(item.path)}
                selected={active}
                sx={{
                  mx: 1,
                  mb: 0.5,
                  borderRadius: 2,
                  minHeight: 44,
                  px: open ? 2 : 1.5,
                  justifyContent: open ? 'initial' : 'center',
                  '&.Mui-selected': {
                    backgroundColor: 'rgba(255,255,255,0.2)',
                    '&:hover': {
                      backgroundColor: 'rgba(255,255,255,0.25)',
                    },
                  },
                  '&:hover': {
                    backgroundColor: 'rgba(255,255,255,0.1)',
                  },
                }}
              >
                <ListItemIcon
                  sx={{
                    minWidth: open ? 36 : 'auto',
                    color: active ? '#FFFFFF' : 'rgba(255,255,255,0.7)',
                    mr: open ? 1.5 : 0,
                  }}
                >
                  {item.icon}
                </ListItemIcon>
                {open && (
                  <ListItemText
                    primary={item.label}
                    primaryTypographyProps={{
                      fontSize: 14,
                      fontWeight: active ? 600 : 400,
                      color: active ? '#FFFFFF' : 'rgba(255,255,255,0.85)',
                    }}
                  />
                )}
              </ListItemButton>
            </Tooltip>
          )
        })}
      </List>
      {open && (
        <Box sx={{ p: 2, borderTop: '1px solid rgba(255,255,255,0.1)' }}>
          <Typography variant="caption" sx={{ color: 'rgba(255,255,255,0.5)' }}>
            Building Management v1.0
          </Typography>
        </Box>
      )}
    </Box>
  )
}

export default Sidebar
