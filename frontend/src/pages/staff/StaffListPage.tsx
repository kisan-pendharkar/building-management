import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Button, IconButton, Tooltip, Box, Stack, FormControl, InputLabel, Select, MenuItem, Avatar,
} from '@mui/material'
import { GridColDef, GridRowParams } from '@mui/x-data-grid'
import AddIcon from '@mui/icons-material/Add'
import EditIcon from '@mui/icons-material/Edit'
import DeleteIcon from '@mui/icons-material/Delete'
import PageHeader from '@/components/common/PageHeader'
import DataTable from '@/components/common/DataTable'
import ConfirmDialog from '@/components/common/ConfirmDialog'
import StatusChip from '@/components/common/StatusChip'
import { useStaff, useDeleteStaff } from '@/hooks/useStaff'
import { formatDate, getInitials } from '@/utils/formatters'
import { STAFF_ROLES } from '@/utils/constants'
import type { StaffRole, StaffStatus } from '@/types/staff.types'

const StaffListPage = () => {
  const navigate = useNavigate()
  const [page, setPage] = useState(0)
  const [pageSize, setPageSize] = useState(25)
  const [search, setSearch] = useState('')
  const [roleFilter, setRoleFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [deleteId, setDeleteId] = useState<string | null>(null)

  const { data, isLoading } = useStaff({
    page: page + 1, page_size: pageSize, search,
    role: roleFilter as StaffRole || undefined,
    status: statusFilter as StaffStatus || undefined,
  })
  const deleteMutation = useDeleteStaff()

  const columns: GridColDef[] = [
    {
      field: 'name',
      headerName: 'Staff Member',
      flex: 1.5,
      minWidth: 180,
      renderCell: (params) => {
        const name = `${params.row.first_name} ${params.row.last_name}`
        return (
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
            <Avatar src={params.row.profile_photo} sx={{ width: 32, height: 32, bgcolor: 'secondary.main', fontSize: 12 }}>
              {getInitials(name)}
            </Avatar>
            <Box>
              <Box sx={{ fontWeight: 600, fontSize: 13 }}>{name}</Box>
              <Box sx={{ color: 'text.secondary', fontSize: 12 }}>{params.row.phone}</Box>
            </Box>
          </Box>
        )
      },
    },
    {
      field: 'role',
      headerName: 'Role',
      width: 160,
      renderCell: (params) => STAFF_ROLES.find((r) => r.value === params.value)?.label || params.value,
    },
    { field: 'department', headerName: 'Department', flex: 1, minWidth: 130, renderCell: (params) => params.value || '-' },
    { field: 'building_name', headerName: 'Building', flex: 1, minWidth: 140 },
    {
      field: 'join_date',
      headerName: 'Join Date',
      width: 120,
      renderCell: (params) => formatDate(params.value as string),
    },
    {
      field: 'status',
      headerName: 'Status',
      width: 110,
      renderCell: (params) => <StatusChip status={params.value as string} />,
    },
    {
      field: 'actions',
      headerName: 'Actions',
      width: 110,
      sortable: false,
      renderCell: (params) => (
        <Box>
          <Tooltip title="Edit">
            <IconButton size="small" onClick={(e) => { e.stopPropagation(); navigate(`/staff/${params.row.id}/edit`) }}>
              <EditIcon fontSize="small" />
            </IconButton>
          </Tooltip>
          <Tooltip title="Delete">
            <IconButton size="small" color="error" onClick={(e) => { e.stopPropagation(); setDeleteId(params.row.id) }}>
              <DeleteIcon fontSize="small" />
            </IconButton>
          </Tooltip>
        </Box>
      ),
    },
  ]

  return (
    <Box>
      <PageHeader
        title="Staff"
        subtitle="Manage building staff members"
        actions={
          <Button variant="contained" startIcon={<AddIcon />} onClick={() => navigate('/staff/new')}>
            Add Staff
          </Button>
        }
      />

      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} sx={{ mb: 2 }}>
        <FormControl size="small" sx={{ minWidth: 160 }}>
          <InputLabel>Role</InputLabel>
          <Select value={roleFilter} label="Role" onChange={(e) => setRoleFilter(e.target.value)}>
            <MenuItem value="">All Roles</MenuItem>
            {STAFF_ROLES.map((r) => <MenuItem key={r.value} value={r.value}>{r.label}</MenuItem>)}
          </Select>
        </FormControl>
        <FormControl size="small" sx={{ minWidth: 130 }}>
          <InputLabel>Status</InputLabel>
          <Select value={statusFilter} label="Status" onChange={(e) => setStatusFilter(e.target.value)}>
            <MenuItem value="">All</MenuItem>
            <MenuItem value="active">Active</MenuItem>
            <MenuItem value="inactive">Inactive</MenuItem>
            <MenuItem value="on_leave">On Leave</MenuItem>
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
        onAdd={() => navigate('/staff/new')}
        addLabel="Add Staff"
        onRowClick={(params: GridRowParams) => navigate(`/staff/${params.row.id}/edit`)}
        emptyMessage="No staff members found."
      />

      <ConfirmDialog
        open={!!deleteId}
        title="Remove Staff Member"
        message="Are you sure you want to remove this staff member?"
        onConfirm={() => {
          if (deleteId) deleteMutation.mutate(deleteId, { onSettled: () => setDeleteId(null) })
        }}
        onCancel={() => setDeleteId(null)}
        loading={deleteMutation.isPending}
      />
    </Box>
  )
}

export default StaffListPage
