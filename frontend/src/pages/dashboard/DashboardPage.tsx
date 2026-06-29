import { Grid, Card, CardContent, CardHeader, Divider, Typography, Box, Chip, Avatar, Skeleton, List, ListItem, ListItemText, ListItemAvatar } from '@mui/material'
import ApartmentIcon from '@mui/icons-material/Apartment'
import PeopleIcon from '@mui/icons-material/People'
import HomeIcon from '@mui/icons-material/Home'
import PaymentIcon from '@mui/icons-material/Payment'
import AttachMoneyIcon from '@mui/icons-material/AttachMoney'
import AccountBalanceWalletIcon from '@mui/icons-material/AccountBalanceWallet'
import WarningIcon from '@mui/icons-material/Warning'
import StatCard from '@/components/dashboard/StatCard'
import IncomeExpenseChart from '@/components/dashboard/IncomeExpenseChart'
import ComplaintStatusChart from '@/components/dashboard/ComplaintStatusChart'
import PageHeader from '@/components/common/PageHeader'
import StatusChip from '@/components/common/StatusChip'
import { useDashboard } from '@/hooks/useDashboard'
import { formatCurrency, formatDate, timeAgo } from '@/utils/formatters'

const DashboardPage = () => {
  const { data, isLoading } = useDashboard()

  const stats = data?.stats

  const statCards = [
    {
      title: 'Total Buildings',
      value: stats?.total_buildings ?? 0,
      icon: <ApartmentIcon />,
      color: '#1565C0',
    },
    {
      title: 'Total Members',
      value: stats?.total_members ?? 0,
      icon: <PeopleIcon />,
      color: '#7B1FA2',
    },
    {
      title: 'Occupied Flats',
      value: `${stats?.occupied_flats ?? 0}/${(stats?.occupied_flats ?? 0) + (stats?.vacant_flats ?? 0)}`,
      icon: <HomeIcon />,
      color: '#2E7D32',
    },
    {
      title: 'Pending Maintenance',
      value: formatCurrency(stats?.pending_maintenance_amount ?? 0),
      icon: <PaymentIcon />,
      color: '#F57C00',
    },
    {
      title: 'Monthly Income',
      value: formatCurrency(stats?.monthly_income ?? 0),
      icon: <AttachMoneyIcon />,
      color: '#00695C',
    },
    {
      title: 'Monthly Expenses',
      value: formatCurrency(stats?.monthly_expenses ?? 0),
      icon: <AccountBalanceWalletIcon />,
      color: '#C62828',
    },
  ]

  return (
    <Box>
      <PageHeader title="Dashboard" subtitle="Welcome back! Here's what's happening." />

      {/* Stat Cards */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        {statCards.map((card) => (
          <Grid item xs={12} sm={6} md={4} lg={2} key={card.title}>
            <StatCard
              title={card.title}
              value={card.value}
              icon={card.icon}
              color={card.color}
              loading={isLoading}
            />
          </Grid>
        ))}
      </Grid>

      {/* Charts */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} md={7}>
          <IncomeExpenseChart data={data?.monthly_financials} loading={isLoading} />
        </Grid>
        <Grid item xs={12} md={5}>
          <ComplaintStatusChart data={data?.complaint_status} loading={isLoading} />
        </Grid>
      </Grid>

      {/* Bottom sections */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardHeader
              title="Maintenance Dues"
              subheader="Overdue payments requiring attention"
              avatar={<WarningIcon color="warning" />}
            />
            <Divider />
            <CardContent sx={{ p: 0 }}>
              {isLoading ? (
                <Box sx={{ p: 2 }}>
                  {[1, 2, 3].map((i) => (
                    <Skeleton key={i} variant="rectangular" height={60} sx={{ mb: 1, borderRadius: 1 }} />
                  ))}
                </Box>
              ) : !data?.maintenance_dues || data.maintenance_dues.length === 0 ? (
                <Box sx={{ p: 4, textAlign: 'center' }}>
                  <Typography color="text.secondary">No overdue maintenance bills</Typography>
                </Box>
              ) : (
                <Box sx={{ maxHeight: 300, overflow: 'auto' }}>
                  {data.maintenance_dues.map((due) => (
                    <Box
                      key={due.id}
                      sx={{
                        px: 2,
                        py: 1.5,
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        borderBottom: '1px solid',
                        borderColor: 'divider',
                        '&:last-child': { borderBottom: 0 },
                      }}
                    >
                      <Box>
                        <Typography variant="body2" fontWeight={600}>
                          {due.member_name}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          Flat {due.flat_number} • {due.building_name}
                        </Typography>
                      </Box>
                      <Box sx={{ textAlign: 'right' }}>
                        <Typography variant="body2" fontWeight={600} color="error.main">
                          {formatCurrency(due.amount)}
                        </Typography>
                        <Chip
                          label={`${due.days_overdue} days overdue`}
                          size="small"
                          color="error"
                          variant="outlined"
                          sx={{ fontSize: 10 }}
                        />
                      </Box>
                    </Box>
                  ))}
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardHeader title="Recent Activities" subheader="Latest system events" />
            <Divider />
            <CardContent sx={{ p: 0 }}>
              {isLoading ? (
                <Box sx={{ p: 2 }}>
                  {[1, 2, 3, 4].map((i) => (
                    <Box key={i} sx={{ display: 'flex', gap: 2, mb: 2 }}>
                      <Skeleton variant="circular" width={36} height={36} />
                      <Box sx={{ flex: 1 }}>
                        <Skeleton variant="text" width="70%" />
                        <Skeleton variant="text" width="40%" />
                      </Box>
                    </Box>
                  ))}
                </Box>
              ) : !data?.recent_activities || data.recent_activities.length === 0 ? (
                <Box sx={{ p: 4, textAlign: 'center' }}>
                  <Typography color="text.secondary">No recent activities</Typography>
                </Box>
              ) : (
                <List dense sx={{ maxHeight: 300, overflow: 'auto' }}>
                  {data.recent_activities.map((activity) => (
                    <ListItem key={activity.id} alignItems="flex-start">
                      <ListItemAvatar>
                        <Avatar sx={{ width: 36, height: 36, fontSize: 14, bgcolor: 'primary.light' }}>
                          {activity.user.charAt(0).toUpperCase()}
                        </Avatar>
                      </ListItemAvatar>
                      <ListItemText
                        primary={
                          <Typography variant="body2" fontWeight={500}>
                            {activity.description}
                          </Typography>
                        }
                        secondary={
                          <Typography variant="caption" color="text.secondary">
                            {activity.user} • {timeAgo(activity.timestamp)}
                          </Typography>
                        }
                      />
                    </ListItem>
                  ))}
                </List>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  )
}

export default DashboardPage
