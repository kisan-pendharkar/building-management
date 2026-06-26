import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import {
  Box, Button, Card, CardContent, CardHeader, Chip, CircularProgress, Divider, FormControl,
  Grid, InputLabel, MenuItem, Select, Stack, TextField, Typography, Avatar, Paper,
} from '@mui/material'
import ArrowBackIcon from '@mui/icons-material/ArrowBack'
import PersonIcon from '@mui/icons-material/Person'
import AssignmentIndIcon from '@mui/icons-material/AssignmentInd'
import PageHeader from '@/components/common/PageHeader'
import StatusChip from '@/components/common/StatusChip'
import { useComplaint, useUpdateComplaint, useAssignComplaint } from '@/hooks/useComplaints'
import { useStaff } from '@/hooks/useStaff'
import { formatDate, formatDateTime, timeAgo } from '@/utils/formatters'
import { COMPLAINT_CATEGORIES } from '@/utils/constants'
import { useAuthStore } from '@/store/authStore'
import { ROLES } from '@/utils/constants'
import type { ComplaintStatus } from '@/types/complaint.types'

const PRIORITY_COLORS: Record<string, 'error' | 'warning' | 'info' | 'default'> = {
  urgent: 'error', high: 'warning', medium: 'info', low: 'default',
}

const ComplaintDetailPage = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const { user } = useAuthStore()
  const isAdmin = user?.role_name === ROLES.ADMIN || user?.role_name === ROLES.SUPERADMIN

  const { data: complaint, isLoading } = useComplaint(id || '')
  const { data: staffData } = useStaff({ status: 'active', page_size: 100 })
  const updateMutation = useUpdateComplaint()
  const assignMutation = useAssignComplaint()

  const [selectedStatus, setSelectedStatus] = useState<ComplaintStatus | ''>('')
  const [resolutionNote, setResolutionNote] = useState('')
  const [selectedStaff, setSelectedStaff] = useState('')

  if (isLoading) {
    return <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>
  }

  if (!complaint) {
    return (
      <Box>
        <Typography>Complaint not found</Typography>
        <Button onClick={() => navigate('/complaints')}>Back to Complaints</Button>
      </Box>
    )
  }

  const handleStatusUpdate = () => {
    if (!selectedStatus) return
    updateMutation.mutate({
      id: complaint.id,
      data: { status: selectedStatus, resolution_note: resolutionNote || undefined },
    })
  }

  const handleAssign = () => {
    if (!selectedStaff) return
    assignMutation.mutate({ id: complaint.id, staffId: selectedStaff })
  }

  return (
    <Box>
      <PageHeader
        title={`Complaint #${complaint.complaint_no}`}
        subtitle={complaint.title}
        actions={
          <Button startIcon={<ArrowBackIcon />} onClick={() => navigate('/complaints')}>
            Back
          </Button>
        }
      />

      <Grid container spacing={3}>
        <Grid item xs={12} md={8}>
          <Card sx={{ mb: 3 }}>
            <CardHeader
              title={
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <Typography variant="h6">{complaint.title}</Typography>
                  <StatusChip status={complaint.status} />
                  <Chip
                    label={complaint.priority.toUpperCase()}
                    size="small"
                    color={PRIORITY_COLORS[complaint.priority]}
                  />
                </Box>
              }
            />
            <Divider />
            <CardContent>
              <Grid container spacing={2} sx={{ mb: 2 }}>
                <Grid item xs={6} sm={3}>
                  <Typography variant="caption" color="text.secondary">Category</Typography>
                  <Typography variant="body2" fontWeight={500}>
                    {COMPLAINT_CATEGORIES.find((c) => c.value === complaint.category)?.label || complaint.category}
                  </Typography>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Typography variant="caption" color="text.secondary">Member</Typography>
                  <Typography variant="body2" fontWeight={500}>{complaint.member_name}</Typography>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Typography variant="caption" color="text.secondary">Flat</Typography>
                  <Typography variant="body2" fontWeight={500}>{complaint.flat_number}</Typography>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Typography variant="caption" color="text.secondary">Raised On</Typography>
                  <Typography variant="body2" fontWeight={500}>{formatDate(complaint.created_at)}</Typography>
                </Grid>
              </Grid>
              <Divider sx={{ my: 2 }} />
              <Typography variant="subtitle2" gutterBottom>Description</Typography>
              <Typography variant="body2" color="text.secondary" sx={{ whiteSpace: 'pre-wrap' }}>
                {complaint.description}
              </Typography>

              {complaint.images && complaint.images.length > 0 && (
                <>
                  <Divider sx={{ my: 2 }} />
                  <Typography variant="subtitle2" gutterBottom>Attachments</Typography>
                  <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                    {complaint.images.map((img) => (
                      <Box
                        key={img.id}
                        component="img"
                        src={img.image_url}
                        sx={{ width: 100, height: 100, objectFit: 'cover', borderRadius: 1, border: '1px solid', borderColor: 'divider' }}
                      />
                    ))}
                  </Box>
                </>
              )}
            </CardContent>
          </Card>

          {/* Timeline */}
          {complaint.history && complaint.history.length > 0 && (
            <Card>
              <CardHeader title="Status History" />
              <Divider />
              <CardContent>
                <Box sx={{ position: 'relative' }}>
                  {complaint.history.map((h, index) => (
                    <Box key={h.id} sx={{ display: 'flex', gap: 2, mb: 2 }}>
                      <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                        <Avatar sx={{ width: 32, height: 32, bgcolor: 'primary.main', fontSize: 12 }}>
                          {index + 1}
                        </Avatar>
                        {index < complaint.history.length - 1 && (
                          <Box sx={{ width: 2, flex: 1, bgcolor: 'divider', my: 0.5 }} />
                        )}
                      </Box>
                      <Box sx={{ pb: 1 }}>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 0.5 }}>
                          <StatusChip status={h.status} />
                          <Typography variant="caption" color="text.secondary">
                            {timeAgo(h.changed_at)}
                          </Typography>
                        </Box>
                        {h.note && (
                          <Typography variant="body2" color="text.secondary">{h.note}</Typography>
                        )}
                        <Typography variant="caption" color="text.disabled">
                          by {h.changed_by} • {formatDateTime(h.changed_at)}
                        </Typography>
                      </Box>
                    </Box>
                  ))}
                </Box>
              </CardContent>
            </Card>
          )}
        </Grid>

        <Grid item xs={12} md={4}>
          {/* Assignment section */}
          {isAdmin && (
            <Card sx={{ mb: 3 }}>
              <CardHeader title="Assignment" avatar={<AssignmentIndIcon color="primary" />} />
              <Divider />
              <CardContent>
                {complaint.assigned_staff_name && (
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 2, p: 1.5, bgcolor: 'action.hover', borderRadius: 1 }}>
                    <PersonIcon color="action" />
                    <Typography variant="body2">
                      Assigned to: <strong>{complaint.assigned_staff_name}</strong>
                    </Typography>
                  </Box>
                )}
                <FormControl fullWidth size="small" sx={{ mb: 1.5 }}>
                  <InputLabel>Assign Staff</InputLabel>
                  <Select value={selectedStaff} label="Assign Staff" onChange={(e) => setSelectedStaff(e.target.value)}>
                    {staffData?.items.map((s) => (
                      <MenuItem key={s.id} value={s.id}>
                        {s.first_name} {s.last_name} ({s.role})
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
                <Button
                  fullWidth
                  variant="contained"
                  disabled={!selectedStaff || assignMutation.isPending}
                  onClick={handleAssign}
                >
                  Assign
                </Button>
              </CardContent>
            </Card>
          )}

          {/* Status update */}
          <Card>
            <CardHeader title="Update Status" />
            <Divider />
            <CardContent>
              <Stack spacing={2}>
                <FormControl fullWidth size="small">
                  <InputLabel>New Status</InputLabel>
                  <Select
                    value={selectedStatus}
                    label="New Status"
                    onChange={(e) => setSelectedStatus(e.target.value as ComplaintStatus)}
                  >
                    <MenuItem value="open">Open</MenuItem>
                    <MenuItem value="in_progress">In Progress</MenuItem>
                    <MenuItem value="resolved">Resolved</MenuItem>
                    <MenuItem value="closed">Closed</MenuItem>
                  </Select>
                </FormControl>
                <TextField
                  fullWidth
                  size="small"
                  label="Resolution Note"
                  multiline
                  rows={3}
                  value={resolutionNote}
                  onChange={(e) => setResolutionNote(e.target.value)}
                  placeholder="Describe the resolution or update..."
                />
                <Button
                  fullWidth
                  variant="contained"
                  disabled={!selectedStatus || updateMutation.isPending}
                  startIcon={updateMutation.isPending ? <CircularProgress size={14} color="inherit" /> : undefined}
                  onClick={handleStatusUpdate}
                >
                  Update Status
                </Button>
              </Stack>
            </CardContent>
          </Card>

          {/* Resolution info */}
          {complaint.resolution_note && (
            <Paper sx={{ p: 2, mt: 2, bgcolor: 'success.50', border: '1px solid', borderColor: 'success.light' }}>
              <Typography variant="subtitle2" color="success.dark" gutterBottom>
                Resolution Note
              </Typography>
              <Typography variant="body2">{complaint.resolution_note}</Typography>
              {complaint.resolved_date && (
                <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
                  Resolved on {formatDate(complaint.resolved_date)}
                </Typography>
              )}
            </Paper>
          )}
        </Grid>
      </Grid>
    </Box>
  )
}

export default ComplaintDetailPage
