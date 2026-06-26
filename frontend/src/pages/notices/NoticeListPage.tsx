import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Box, Button, Card, CardActions, CardContent, Chip, Divider, FormControl,
  Grid, IconButton, InputLabel, MenuItem, Select, Stack, Tooltip, Typography,
  Alert, CircularProgress,
} from '@mui/material'
import AddIcon from '@mui/icons-material/Add'
import EditIcon from '@mui/icons-material/Edit'
import DeleteIcon from '@mui/icons-material/Delete'
import PublishIcon from '@mui/icons-material/Publish'
import UnpublishedIcon from '@mui/icons-material/Unpublished'
import PushPinIcon from '@mui/icons-material/PushPin'
import PageHeader from '@/components/common/PageHeader'
import ConfirmDialog from '@/components/common/ConfirmDialog'
import { useNotices, useDeleteNotice, usePublishNotice, useUnpublishNotice } from '@/hooks/useNotices'
import { formatDate, truncateText } from '@/utils/formatters'
import { NOTICE_CATEGORIES } from '@/utils/constants'
import { useAuthStore } from '@/store/authStore'
import { ROLES } from '@/utils/constants'
import type { NoticeStatus } from '@/types/notice.types'

const CATEGORY_COLORS: Record<string, 'default' | 'primary' | 'secondary' | 'error' | 'warning' | 'info' | 'success'> = {
  general: 'default',
  maintenance: 'warning',
  meeting: 'primary',
  payment: 'error',
  rules: 'secondary',
  emergency: 'error',
  event: 'success',
}

const NoticeListPage = () => {
  const navigate = useNavigate()
  const { user } = useAuthStore()
  const isAdmin = user?.role_name === ROLES.ADMIN || user?.role_name === ROLES.SUPERADMIN
  const [statusFilter, setStatusFilter] = useState('')
  const [categoryFilter, setCategoryFilter] = useState('')
  const [deleteId, setDeleteId] = useState<string | null>(null)

  const { data, isLoading } = useNotices({
    status: statusFilter as NoticeStatus || undefined,
    category: categoryFilter || undefined,
    page_size: 50,
  })
  const deleteMutation = useDeleteNotice()
  const publishMutation = usePublishNotice()
  const unpublishMutation = useUnpublishNotice()

  return (
    <Box>
      <PageHeader
        title="Notices"
        subtitle="Manage building notices and announcements"
        actions={
          isAdmin && (
            <Button variant="contained" startIcon={<AddIcon />} onClick={() => navigate('/notices/new')}>
              Create Notice
            </Button>
          )
        }
      />

      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} sx={{ mb: 3 }}>
        <FormControl size="small" sx={{ minWidth: 130 }}>
          <InputLabel>Status</InputLabel>
          <Select value={statusFilter} label="Status" onChange={(e) => setStatusFilter(e.target.value)}>
            <MenuItem value="">All</MenuItem>
            <MenuItem value="published">Published</MenuItem>
            <MenuItem value="draft">Draft</MenuItem>
            <MenuItem value="expired">Expired</MenuItem>
          </Select>
        </FormControl>
        <FormControl size="small" sx={{ minWidth: 150 }}>
          <InputLabel>Category</InputLabel>
          <Select value={categoryFilter} label="Category" onChange={(e) => setCategoryFilter(e.target.value)}>
            <MenuItem value="">All Categories</MenuItem>
            {NOTICE_CATEGORIES.map((c) => <MenuItem key={c.value} value={c.value}>{c.label}</MenuItem>)}
          </Select>
        </FormControl>
      </Stack>

      {isLoading ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', py: 6 }}>
          <CircularProgress />
        </Box>
      ) : data?.items.length === 0 ? (
        <Alert severity="info">No notices found. {isAdmin && 'Create your first notice.'}</Alert>
      ) : (
        <Grid container spacing={2}>
          {data?.items.map((notice) => (
            <Grid item xs={12} sm={6} md={4} key={notice.id}>
              <Card
                sx={{
                  height: '100%',
                  display: 'flex',
                  flexDirection: 'column',
                  border: notice.is_pinned ? '2px solid' : '1px solid',
                  borderColor: notice.is_pinned ? 'warning.main' : 'divider',
                }}
              >
                <CardContent sx={{ flex: 1 }}>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 1 }}>
                    <Chip
                      label={NOTICE_CATEGORIES.find((c) => c.value === notice.category)?.label || notice.category}
                      size="small"
                      color={CATEGORY_COLORS[notice.category] || 'default'}
                    />
                    <Box sx={{ display: 'flex', gap: 0.5 }}>
                      {notice.is_pinned && <PushPinIcon sx={{ fontSize: 16, color: 'warning.main' }} />}
                      <Chip
                        label={notice.status.charAt(0).toUpperCase() + notice.status.slice(1)}
                        size="small"
                        color={notice.status === 'published' ? 'success' : notice.status === 'draft' ? 'default' : 'warning'}
                      />
                    </Box>
                  </Box>
                  <Typography variant="subtitle1" fontWeight={600} gutterBottom sx={{ mt: 1 }}>
                    {notice.title}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 1.5 }}>
                    {truncateText(notice.content, 150)}
                  </Typography>
                  <Stack direction="row" spacing={2}>
                    <Box>
                      <Typography variant="caption" color="text.disabled">Published</Typography>
                      <Typography variant="caption" display="block">
                        {notice.publish_date ? formatDate(notice.publish_date) : 'Not set'}
                      </Typography>
                    </Box>
                    {notice.expiry_date && (
                      <Box>
                        <Typography variant="caption" color="text.disabled">Expires</Typography>
                        <Typography variant="caption" display="block">
                          {formatDate(notice.expiry_date)}
                        </Typography>
                      </Box>
                    )}
                  </Stack>
                </CardContent>
                {isAdmin && (
                  <>
                    <Divider />
                    <CardActions sx={{ px: 1 }}>
                      {notice.status === 'draft' ? (
                        <Tooltip title="Publish">
                          <IconButton size="small" color="success" onClick={() => publishMutation.mutate(notice.id)}>
                            <PublishIcon fontSize="small" />
                          </IconButton>
                        </Tooltip>
                      ) : notice.status === 'published' ? (
                        <Tooltip title="Unpublish">
                          <IconButton size="small" color="warning" onClick={() => unpublishMutation.mutate(notice.id)}>
                            <UnpublishedIcon fontSize="small" />
                          </IconButton>
                        </Tooltip>
                      ) : null}
                      <Tooltip title="Edit">
                        <IconButton size="small" onClick={() => navigate(`/notices/${notice.id}/edit`)}>
                          <EditIcon fontSize="small" />
                        </IconButton>
                      </Tooltip>
                      <Tooltip title="Delete">
                        <IconButton size="small" color="error" onClick={() => setDeleteId(notice.id)}>
                          <DeleteIcon fontSize="small" />
                        </IconButton>
                      </Tooltip>
                    </CardActions>
                  </>
                )}
              </Card>
            </Grid>
          ))}
        </Grid>
      )}

      <ConfirmDialog
        open={!!deleteId}
        title="Delete Notice"
        message="Are you sure you want to delete this notice?"
        onConfirm={() => {
          if (deleteId) deleteMutation.mutate(deleteId, { onSettled: () => setDeleteId(null) })
        }}
        onCancel={() => setDeleteId(null)}
        loading={deleteMutation.isPending}
      />
    </Box>
  )
}

export default NoticeListPage
