import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Button, IconButton, Tooltip, Box, Stack, FormControl, InputLabel,
  Select, MenuItem, Chip,
} from '@mui/material'
import { GridColDef, GridRowParams } from '@mui/x-data-grid'
import AddIcon from '@mui/icons-material/Add'
import VisibilityIcon from '@mui/icons-material/Visibility'
import PageHeader from '@/components/common/PageHeader'
import DataTable from '@/components/common/DataTable'
import StatusChip from '@/components/common/StatusChip'
import { useComplaints } from '@/hooks/useComplaints'
import { useBuildings } from '@/hooks/useBuildings'
import { formatDate } from '@/utils/formatters'
import { COMPLAINT_CATEGORIES, COMPLAINT_PRIORITIES } from '@/utils/constants'
import type { ComplaintStatus, ComplaintPriority, ComplaintCategory } from '@/types/complaint.types'

const getPriorityColor = (priority: ComplaintPriority): 'error' | 'warning' | 'info' | 'default' => {
  switch (priority) {
    case 'urgent': return 'error'
    case 'high': return 'warning'
    case 'medium': return 'info'
    default: return 'default'
  }
}

const ComplaintListPage = () => {
  const navigate = useNavigate()
  const [page, setPage] = useState(0)
  const [pageSize, setPageSize] = useState(25)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [priorityFilter, setPriorityFilter] = useState('')
  const [categoryFilter, setCategoryFilter] = useState('')

  const { data, isLoading } = useComplaints({
    page: page + 1, page_size: pageSize, search,
    status: statusFilter as ComplaintStatus || undefined,
    priority: priorityFilter as ComplaintPriority || undefined,
    category: categoryFilter as ComplaintCategory || undefined,
  })

  const columns: GridColDef[] = [
    { field: 'complaint_no', headerName: 'Complaint No', width: 140 },
    { field: 'title', headerName: 'Title', flex: 1.5, minWidth: 180 },
    {
      field: 'category',
      headerName: 'Category',
      width: 130,
      renderCell: (params) => (
        <Chip
          label={COMPLAINT_CATEGORIES.find((c) => c.value === params.value)?.label || params.value}
          size="small"
          variant="outlined"
        />
      ),
    },
    {
      field: 'priority',
      headerName: 'Priority',
      width: 110,
      renderCell: (params) => (
        <Chip
          label={(params.value as string).toUpperCase()}
          size="small"
          color={getPriorityColor(params.value as ComplaintPriority)}
        />
      ),
    },
    {
      field: 'status',
      headerName: 'Status',
      width: 120,
      renderCell: (params) => <StatusChip status={params.value as string} />,
    },
    { field: 'member_name', headerName: 'Member', flex: 1, minWidth: 130 },
    {
      field: 'created_at',
      headerName: 'Date',
      width: 120,
      renderCell: (params) => formatDate(params.value as string),
    },
    {
      field: 'actions',
      headerName: 'Actions',
      width: 90,
      sortable: false,
      renderCell: (params) => (
        <Tooltip title="View Details">
          <IconButton size="small" onClick={(e) => { e.stopPropagation(); navigate(`/complaints/${params.row.id}`) }}>
            <VisibilityIcon fontSize="small" />
          </IconButton>
        </Tooltip>
      ),
    },
  ]

  return (
    <Box>
      <PageHeader
        title="Complaints"
        subtitle="Manage and track resident complaints"
        actions={
          <Button variant="contained" startIcon={<AddIcon />} onClick={() => navigate('/complaints/new')}>
            Raise Complaint
          </Button>
        }
      />

      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} sx={{ mb: 2, flexWrap: 'wrap' }}>
        <FormControl size="small" sx={{ minWidth: 130 }}>
          <InputLabel>Status</InputLabel>
          <Select value={statusFilter} label="Status" onChange={(e) => setStatusFilter(e.target.value)}>
            <MenuItem value="">All</MenuItem>
            <MenuItem value="open">Open</MenuItem>
            <MenuItem value="in_progress">In Progress</MenuItem>
            <MenuItem value="resolved">Resolved</MenuItem>
            <MenuItem value="closed">Closed</MenuItem>
          </Select>
        </FormControl>
        <FormControl size="small" sx={{ minWidth: 130 }}>
          <InputLabel>Priority</InputLabel>
          <Select value={priorityFilter} label="Priority" onChange={(e) => setPriorityFilter(e.target.value)}>
            <MenuItem value="">All</MenuItem>
            {COMPLAINT_PRIORITIES.map((p) => <MenuItem key={p.value} value={p.value}>{p.label}</MenuItem>)}
          </Select>
        </FormControl>
        <FormControl size="small" sx={{ minWidth: 140 }}>
          <InputLabel>Category</InputLabel>
          <Select value={categoryFilter} label="Category" onChange={(e) => setCategoryFilter(e.target.value)}>
            <MenuItem value="">All</MenuItem>
            {COMPLAINT_CATEGORIES.map((c) => <MenuItem key={c.value} value={c.value}>{c.label}</MenuItem>)}
          </Select>
        </FormControl>
      </Stack>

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
        onRowClick={(params: GridRowParams) => navigate(`/complaints/${params.row.id}`)}
        emptyMessage="No complaints found."
      />
    </Box>
  )
}

export default ComplaintListPage
