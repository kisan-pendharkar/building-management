import { useState } from 'react'
import { Box, Chip, FormControl, InputLabel, MenuItem, Select, Stack, TextField, Typography } from '@mui/material'
import { GridColDef } from '@mui/x-data-grid'
import PageHeader from '@/components/common/PageHeader'
import DataTable from '@/components/common/DataTable'
import { useAuditLogs } from '@/hooks/useReports'
import { formatDateTime } from '@/utils/formatters'

type ActionType = 'CREATE' | 'UPDATE' | 'DELETE' | 'LOGIN' | 'LOGOUT' | 'VIEW'

const ACTION_COLORS: Record<ActionType, 'info' | 'warning' | 'error' | 'success' | 'default'> = {
  CREATE: 'info',
  UPDATE: 'warning',
  DELETE: 'error',
  LOGIN: 'success',
  LOGOUT: 'default',
  VIEW: 'default',
}

const AuditLogPage = () => {
  const [page, setPage] = useState(0)
  const [pageSize, setPageSize] = useState(25)
  const [search, setSearch] = useState('')
  const [actionFilter, setActionFilter] = useState('')
  const [resourceTypeFilter, setResourceTypeFilter] = useState('')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')

  const { data, isLoading } = useAuditLogs({
    page: page + 1,
    page_size: pageSize,
    action: actionFilter || undefined,
    resource_type: resourceTypeFilter || undefined,
    start_date: startDate || undefined,
    end_date: endDate || undefined,
  })

  const columns: GridColDef[] = [
    {
      field: 'created_at',
      headerName: 'Timestamp',
      width: 170,
      renderCell: (params) => (
        <Typography variant="caption" fontFamily="monospace">
          {formatDateTime(params.value as string)}
        </Typography>
      ),
    },
    { field: 'user', headerName: 'User', flex: 1, minWidth: 140 },
    {
      field: 'action',
      headerName: 'Action',
      width: 100,
      renderCell: (params) => (
        <Chip
          label={params.value as string}
          size="small"
          color={ACTION_COLORS[params.value as ActionType] || 'default'}
        />
      ),
    },
    { field: 'resource_type', headerName: 'Resource Type', width: 150 },
    { field: 'resource_id', headerName: 'Resource ID', width: 250, renderCell: (params) => (
      <Typography variant="caption" fontFamily="monospace" fontSize={11}>
        {params.value as string}
      </Typography>
    )},
    { field: 'ip_address', headerName: 'IP Address', width: 130 },
    {
      field: 'status',
      headerName: 'Status',
      width: 100,
      renderCell: (params) => (
        <Chip
          label={params.value as string}
          size="small"
          color={params.value === 'success' ? 'success' : 'error'}
        />
      ),
    },
  ]

  return (
    <Box>
      <PageHeader title="Audit Logs" subtitle="System activity and access logs (Admin only)" />

      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} sx={{ mb: 2, flexWrap: 'wrap' }}>
        <FormControl size="small" sx={{ minWidth: 130 }}>
          <InputLabel>Action</InputLabel>
          <Select value={actionFilter} label="Action" onChange={(e) => setActionFilter(e.target.value)}>
            <MenuItem value="">All</MenuItem>
            <MenuItem value="CREATE">CREATE</MenuItem>
            <MenuItem value="UPDATE">UPDATE</MenuItem>
            <MenuItem value="DELETE">DELETE</MenuItem>
            <MenuItem value="LOGIN">LOGIN</MenuItem>
            <MenuItem value="LOGOUT">LOGOUT</MenuItem>
          </Select>
        </FormControl>
        <FormControl size="small" sx={{ minWidth: 160 }}>
          <InputLabel>Resource Type</InputLabel>
          <Select value={resourceTypeFilter} label="Resource Type" onChange={(e) => setResourceTypeFilter(e.target.value)}>
            <MenuItem value="">All</MenuItem>
            {['Building', 'Flat', 'Member', 'Maintenance', 'Expense', 'Complaint', 'Notice', 'Staff', 'User'].map((r) => (
              <MenuItem key={r} value={r}>{r}</MenuItem>
            ))}
          </Select>
        </FormControl>
        <TextField
          size="small"
          label="From Date"
          type="date"
          InputLabelProps={{ shrink: true }}
          value={startDate}
          onChange={(e) => setStartDate(e.target.value)}
        />
        <TextField
          size="small"
          label="To Date"
          type="date"
          InputLabelProps={{ shrink: true }}
          value={endDate}
          onChange={(e) => setEndDate(e.target.value)}
        />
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
        emptyMessage="No audit log entries found."
      />
    </Box>
  )
}

export default AuditLogPage
