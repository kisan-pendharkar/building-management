import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button, IconButton, Tooltip, Box, Avatar, Select, MenuItem, FormControl, InputLabel, Stack } from '@mui/material'
import { GridColDef, GridRowParams } from '@mui/x-data-grid'
import AddIcon from '@mui/icons-material/Add'
import EditIcon from '@mui/icons-material/Edit'
import DeleteIcon from '@mui/icons-material/Delete'
import FileDownloadIcon from '@mui/icons-material/FileDownload'
import PageHeader from '@/components/common/PageHeader'
import DataTable from '@/components/common/DataTable'
import ConfirmDialog from '@/components/common/ConfirmDialog'
import StatusChip from '@/components/common/StatusChip'
import { useMembers, useDeleteMember, useExportMembers } from '@/hooks/useMembers'
import { getInitials } from '@/utils/formatters'

const MemberListPage = () => {
  const navigate = useNavigate()
  const [page, setPage] = useState(0)
  const [pageSize, setPageSize] = useState(25)
  const [search, setSearch] = useState('')
  const [memberType, setMemberType] = useState('')
  const [buildingFilter, setBuildingFilter] = useState('')
  const [deleteId, setDeleteId] = useState<string | null>(null)

  const { data, isLoading } = useMembers({
    page: page + 1,
    page_size: pageSize,
    search,
    member_type: memberType || undefined,
    building_id: buildingFilter || undefined,
  })
  const deleteMutation = useDeleteMember()
  const exportMutation = useExportMembers()

  const columns: GridColDef[] = [
    {
      field: 'name',
      headerName: 'Member',
      flex: 1.5,
      minWidth: 180,
      renderCell: (params) => {
        const name = `${params.row.first_name} ${params.row.last_name}`
        return (
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
            <Avatar
              src={params.row.profile_photo}
              sx={{ width: 32, height: 32, fontSize: 12, bgcolor: 'primary.main' }}
            >
              {getInitials(name)}
            </Avatar>
            <Box>
              <Box sx={{ fontWeight: 600, fontSize: 13 }}>{name}</Box>
              <Box sx={{ color: 'text.secondary', fontSize: 12 }}>{params.row.email}</Box>
            </Box>
          </Box>
        )
      },
    },
    { field: 'phone', headerName: 'Phone', width: 140 },
    { field: 'flat_number', headerName: 'Flat No', width: 100 },
    { field: 'building_name', headerName: 'Building', flex: 1, minWidth: 140 },
    {
      field: 'member_type',
      headerName: 'Type',
      width: 100,
      renderCell: (params) => (
        <StatusChip status={params.value as string} />
      ),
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
            <IconButton
              size="small"
              onClick={(e) => {
                e.stopPropagation()
                navigate(`/members/${params.row.id}/edit`)
              }}
            >
              <EditIcon fontSize="small" />
            </IconButton>
          </Tooltip>
          <Tooltip title="Delete">
            <IconButton
              size="small"
              color="error"
              onClick={(e) => {
                e.stopPropagation()
                setDeleteId(params.row.id)
              }}
            >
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
        title="Members"
        subtitle="Manage all building residents"
        actions={
          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={() => navigate('/members/new')}
          >
            Add Member
          </Button>
        }
      />

      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} sx={{ mb: 2 }}>
        <FormControl size="small" sx={{ minWidth: 160 }}>
          <InputLabel>Member Type</InputLabel>
          <Select
            value={memberType}
            label="Member Type"
            onChange={(e) => setMemberType(e.target.value)}
          >
            <MenuItem value="">All</MenuItem>
            <MenuItem value="owner">Owner</MenuItem>
            <MenuItem value="tenant">Tenant</MenuItem>
          </Select>
        </FormControl>
        <Button
          variant="outlined"
          startIcon={<FileDownloadIcon />}
          onClick={() => exportMutation.mutate()}
          disabled={exportMutation.isPending}
        >
          Export
        </Button>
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
        onAdd={() => navigate('/members/new')}
        addLabel="Add Member"
        onRowClick={(params: GridRowParams) => navigate(`/members/${params.row.id}`)}
        emptyMessage="No members found. Add your first member."
      />

      <ConfirmDialog
        open={!!deleteId}
        title="Delete Member"
        message="Are you sure you want to delete this member? This action cannot be undone."
        onConfirm={() => {
          if (deleteId) {
            deleteMutation.mutate(deleteId, { onSettled: () => setDeleteId(null) })
          }
        }}
        onCancel={() => setDeleteId(null)}
        loading={deleteMutation.isPending}
      />
    </Box>
  )
}

export default MemberListPage
