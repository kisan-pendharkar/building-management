import { useState } from 'react'
import {
  Box, Button, List, ListItem, ListItemAvatar, ListItemText, Avatar,
  Typography, Chip, Divider, Tabs, Tab, Paper, CircularProgress,
} from '@mui/material'
import PaymentIcon from '@mui/icons-material/Payment'
import ReportProblemIcon from '@mui/icons-material/ReportProblem'
import AnnouncementIcon from '@mui/icons-material/Announcement'
import PersonAddIcon from '@mui/icons-material/PersonAdd'
import InfoIcon from '@mui/icons-material/Info'
import DoneAllIcon from '@mui/icons-material/DoneAll'
import PageHeader from '@/components/common/PageHeader'
import { useNotifications, useMarkNotificationRead, useMarkAllNotificationsRead } from '@/hooks/useNotifications'
import { timeAgo } from '@/utils/formatters'
import type { NotificationType } from '@/types/notification.types'

const getIcon = (type: NotificationType) => {
  switch (type) {
    case 'maintenance_due':
    case 'maintenance_paid':
    case 'payment':
      return <PaymentIcon />
    case 'complaint_update':
      return <ReportProblemIcon />
    case 'notice':
    case 'announcement':
      return <AnnouncementIcon />
    case 'visitor':
      return <PersonAddIcon />
    default:
      return <InfoIcon />
  }
}

const getIconColor = (type: NotificationType): string => {
  switch (type) {
    case 'maintenance_due': return '#F57C00'
    case 'maintenance_paid':
    case 'payment': return '#2E7D32'
    case 'complaint_update': return '#C62828'
    case 'notice':
    case 'announcement': return '#1565C0'
    case 'visitor': return '#7B1FA2'
    default: return '#757575'
  }
}

const NotificationsPage = () => {
  const [tab, setTab] = useState(0)
  const [page] = useState(1)

  const { data, isLoading } = useNotifications({
    page,
    page_size: 50,
    is_read: tab === 1 ? false : tab === 2 ? true : undefined,
  })
  const markRead = useMarkNotificationRead()
  const markAllRead = useMarkAllNotificationsRead()

  const notifications = data?.items ?? []
  const unreadCount = notifications.filter((n) => !n.is_read).length

  return (
    <Box>
      <PageHeader
        title="Notifications"
        subtitle="Stay updated with all system activities"
        actions={
          unreadCount > 0 && (
            <Button
              variant="outlined"
              startIcon={<DoneAllIcon />}
              onClick={() => markAllRead.mutate()}
              disabled={markAllRead.isPending}
            >
              Mark All Read
            </Button>
          )
        }
      />

      <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ mb: 2 }}>
        <Tab label="All" />
        <Tab
          label={
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.75 }}>
              Unread
              {unreadCount > 0 && (
                <Chip label={unreadCount} size="small" color="error" sx={{ height: 18, fontSize: 11 }} />
              )}
            </Box>
          }
        />
        <Tab label="Read" />
      </Tabs>

      <Paper elevation={0} sx={{ border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
        {isLoading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 6 }}>
            <CircularProgress />
          </Box>
        ) : notifications.length === 0 ? (
          <Box sx={{ py: 8, textAlign: 'center' }}>
            <AnnouncementIcon sx={{ fontSize: 48, color: 'text.disabled', mb: 1 }} />
            <Typography color="text.secondary">No notifications</Typography>
          </Box>
        ) : (
          <List disablePadding>
            {notifications.map((notification, index) => (
              <Box key={notification.id}>
                <ListItem
                  alignItems="flex-start"
                  sx={{
                    bgcolor: notification.is_read ? 'transparent' : 'action.hover',
                    cursor: 'pointer',
                    '&:hover': { bgcolor: 'action.selected' },
                    py: 2,
                  }}
                  onClick={() => {
                    if (!notification.is_read) markRead.mutate(notification.id)
                  }}
                >
                  <ListItemAvatar>
                    <Avatar sx={{ bgcolor: getIconColor(notification.type) + '20', color: getIconColor(notification.type) }}>
                      {getIcon(notification.type)}
                    </Avatar>
                  </ListItemAvatar>
                  <ListItemText
                    primary={
                      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                        <Typography variant="body1" fontWeight={notification.is_read ? 400 : 600}>
                          {notification.title}
                        </Typography>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <Typography variant="caption" color="text.disabled">
                            {timeAgo(notification.created_at)}
                          </Typography>
                          {!notification.is_read && (
                            <Box sx={{ width: 8, height: 8, borderRadius: '50%', bgcolor: 'primary.main' }} />
                          )}
                        </Box>
                      </Box>
                    }
                    secondary={
                      <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
                        {notification.message}
                      </Typography>
                    }
                  />
                </ListItem>
                {index < notifications.length - 1 && <Divider />}
              </Box>
            ))}
          </List>
        )}
      </Paper>
    </Box>
  )
}

export default NotificationsPage
