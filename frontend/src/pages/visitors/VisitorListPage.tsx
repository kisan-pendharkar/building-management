import { useState } from 'react'
import {
  Box, Button, IconButton, Stack, Tab, Tabs, Tooltip, Typography, Dialog,
  DialogTitle, DialogContent, DialogActions, TextField, FormControl, InputLabel,
  Select, MenuItem, Grid, CircularProgress,
} from '@mui/material'
import { GridColDef } from '@mui/x-data-grid'
import LogoutIcon from '@mui/icons-material/Logout'
import PersonAddIcon from '@mui/icons-material/PersonAdd'
import PageHeader from '@/components/common/PageHeader'
import DataTable from '@/components/common/DataTable'
import { useVisitors, useCheckInVisitor, useCheckOutVisitor } from '@/hooks/useVisitors'
import { useBuildings } from '@/hooks/useBuildings'
import { useAllFlats } from '@/hooks/useFlats'
import { formatDateTime, formatDate } from '@/utils/formatters'
import { VISITOR_PURPOSES } from '@/utils/constants'
import type { VisitorCheckInRequest } from '@/types/visitor.types'

const VisitorListPage = () => {
  const [tab, setTab] = useState(0)
  const [page, setPage] = useState(0)
  const [pageSize, setPageSize] = useState(25)
  const [search, setSearch] = useState('')
  const [checkInOpen, setCheckInOpen] = useState(false)
  const [selectedBuilding, setSelectedBuilding] = useState('')
  const [form, setForm] = useState<Partial<VisitorCheckInRequest>>({
    purpose: 'personal',
    host_name: '',
  })

  const { data, isLoading } = useVisitors({
    page: page + 1,
    page_size: pageSize,
    search,
    active_only: tab === 0 ? true : undefined,
  })
  const { data: buildingsData } = useBuildings({ page_size: 100 })
  const { data: flatsData } = useAllFlats({ building_id: selectedBuilding, page_size: 200 })
  const checkInMutation = useCheckInVisitor()
  const checkOutMutation = useCheckOutVisitor()

  const getDuration = (checkIn: string, checkOut: string | null) => {
    if (!checkOut) return 'Active'
    const diff = new Date(checkOut).getTime() - new Date(checkIn).getTime()
    const hours = Math.floor(diff / 3600000)
    const minutes = Math.floor((diff % 3600000) / 60000)
    if (hours > 0) return `${hours}h ${minutes}m`
    return `${minutes}m`
  }

  const columns: GridColDef[] = [
    { field: 'visitor_name', headerName: 'Visitor Name', flex: 1, minWidth: 150 },
    { field: 'visitor_phone', headerName: 'Phone', width: 130 },
    {
      field: 'purpose',
      headerName: 'Purpose',
      width: 120,
      renderCell: (params) => VISITOR_PURPOSES.find((p) => p.value === params.value)?.label || params.value,
    },
    { field: 'flat_number', headerName: 'Flat', width: 90 },
    {
      field: 'check_in_time',
      headerName: 'Check In',
      width: 160,
      renderCell: (params) => formatDateTime(params.value as string),
    },
    {
      field: 'check_out_time',
      headerName: 'Check Out',
      width: 160,
      renderCell: (params) => params.value ? formatDateTime(params.value as string) : (
        <Typography variant="caption" color="success.main" fontWeight={600}>Active</Typography>
      ),
    },
    {
      field: 'duration',
      headerName: 'Duration',
      width: 100,
      renderCell: (params) => getDuration(params.row.check_in_time, params.row.check_out_time),
    },
    {
      field: 'actions',
      headerName: 'Actions',
      width: 100,
      sortable: false,
      renderCell: (params) => (
        !params.row.check_out_time ? (
          <Tooltip title="Check Out">
            <IconButton
              size="small"
              color="warning"
              onClick={(e) => { e.stopPropagation(); checkOutMutation.mutate(params.row.id) }}
            >
              <LogoutIcon fontSize="small" />
            </IconButton>
          </Tooltip>
        ) : null
      ),
    },
  ]

  const handleCheckIn = () => {
    if (!form.building_id || !form.flat_id || !form.visitor_name || !form.visitor_phone || !form.host_name) return
    checkInMutation.mutate(form as VisitorCheckInRequest, {
      onSuccess: () => {
        setCheckInOpen(false)
        setForm({ purpose: 'personal', host_name: '' })
        setSelectedBuilding('')
      },
    })
  }

  return (
    <Box>
      <PageHeader
        title="Visitors"
        subtitle="Track visitor check-ins and check-outs"
        actions={
          <Button variant="contained" startIcon={<PersonAddIcon />} onClick={() => setCheckInOpen(true)}>
            Check In Visitor
          </Button>
        }
      />

      <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ mb: 2 }}>
        <Tab label="Active Visitors" />
        <Tab label="All Visitors" />
      </Tabs>

      <DataTable
        columns={columns}
        rows={(data?.items ?? []) as unknown as Record<string, unknown>[]}
        loading={isLoading}
        total={data?.total}
        page={page}
        pageSize={pageSize}
        onPageChange={setPage}
        onPageSizeChange={setPageSize}
        searchValue={search}
        onSearchChange={setSearch}
        emptyMessage={tab === 0 ? 'No active visitors' : 'No visitor records found.'}
      />

      <Dialog open={checkInOpen} onClose={() => setCheckInOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Check In Visitor</DialogTitle>
        <DialogContent sx={{ pt: 2 }}>
          <Grid container spacing={2} sx={{ mt: 0 }}>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth size="small" label="Visitor Name *"
                value={form.visitor_name || ''}
                onChange={(e) => setForm({ ...form, visitor_name: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth size="small" label="Visitor Phone *"
                value={form.visitor_phone || ''}
                onChange={(e) => setForm({ ...form, visitor_phone: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <FormControl fullWidth size="small">
                <InputLabel>Building *</InputLabel>
                <Select
                  value={form.building_id || ''}
                  label="Building *"
                  onChange={(e) => {
                    setSelectedBuilding(e.target.value)
                    setForm({ ...form, building_id: e.target.value, flat_id: '' })
                  }}
                >
                  {buildingsData?.items.map((b) => <MenuItem key={b.id} value={b.id}>{b.name}</MenuItem>)}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6}>
              <FormControl fullWidth size="small" disabled={!selectedBuilding}>
                <InputLabel>Flat *</InputLabel>
                <Select
                  value={form.flat_id || ''}
                  label="Flat *"
                  onChange={(e) => setForm({ ...form, flat_id: e.target.value })}
                >
                  {flatsData?.items.map((f) => <MenuItem key={f.id} value={f.id}>{f.flat_number}</MenuItem>)}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6}>
              <FormControl fullWidth size="small">
                <InputLabel>Purpose</InputLabel>
                <Select value={form.purpose || 'personal'} label="Purpose" onChange={(e) => setForm({ ...form, purpose: e.target.value as 'personal' })}>
                  {VISITOR_PURPOSES.map((p) => <MenuItem key={p.value} value={p.value}>{p.label}</MenuItem>)}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth size="small" label="Host Name *"
                value={form.host_name || ''}
                onChange={(e) => setForm({ ...form, host_name: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth size="small" label="Vehicle Number"
                value={form.vehicle_number || ''}
                onChange={(e) => setForm({ ...form, vehicle_number: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth size="small" label="Notes"
                value={form.notes || ''}
                onChange={(e) => setForm({ ...form, notes: e.target.value })}
              />
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button onClick={() => setCheckInOpen(false)}>Cancel</Button>
          <Button
            variant="contained"
            onClick={handleCheckIn}
            disabled={checkInMutation.isPending || !form.visitor_name || !form.visitor_phone || !form.flat_id || !form.host_name}
            startIcon={checkInMutation.isPending ? <CircularProgress size={14} color="inherit" /> : undefined}
          >
            Check In
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}

export default VisitorListPage
