import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button, IconButton, Tooltip, Box, Chip } from '@mui/material'
import { GridColDef, GridRowParams } from '@mui/x-data-grid'
import AddIcon from '@mui/icons-material/Add'
import EditIcon from '@mui/icons-material/Edit'
import DeleteIcon from '@mui/icons-material/Delete'
import ApartmentIcon from '@mui/icons-material/Apartment'
import PageHeader from '@/components/common/PageHeader'
import DataTable from '@/components/common/DataTable'
import ConfirmDialog from '@/components/common/ConfirmDialog'
import StatusChip from '@/components/common/StatusChip'
import { useBuildings, useDeleteBuilding } from '@/hooks/useBuildings'
import type { Building } from '@/types/building.types'

const BuildingListPage = () => {
  const navigate = useNavigate()
  const [page, setPage] = useState(0)
  const [pageSize, setPageSize] = useState(25)
  const [search, setSearch] = useState('')
  const [deleteId, setDeleteId] = useState<string | null>(null)

  const { data, isLoading } = useBuildings({ page: page + 1, page_size: pageSize, search })
  const deleteMutation = useDeleteBuilding()

  const columns: GridColDef[] = [
    {
      field: 'name',
      headerName: 'Building Name',
      flex: 1.5,
      minWidth: 180,
      renderCell: (params) => (
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <ApartmentIcon fontSize="small" color="primary" />
          <span>{params.value}</span>
        </Box>
      ),
    },
    { field: 'city', headerName: 'City', flex: 1, minWidth: 120 },
    { field: 'state', headerName: 'State', flex: 1, minWidth: 120 },
    {
      field: 'total_floors',
      headerName: 'Floors',
      width: 90,
      type: 'number',
    },
    {
      field: 'total_flats',
      headerName: 'Total Flats',
      width: 110,
      type: 'number',
    },
    {
      field: 'amenities',
      headerName: 'Amenities',
      flex: 1.5,
      minWidth: 160,
      renderCell: (params) => {
        const amenities = params.value as string[]
        if (!amenities || amenities.length === 0) return '-'
        return (
          <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap' }}>
            {amenities.slice(0, 2).map((a) => (
              <Chip key={a} label={a} size="small" variant="outlined" />
            ))}
            {amenities.length > 2 && (
              <Chip label={`+${amenities.length - 2}`} size="small" />
            )}
          </Box>
        )
      },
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
      width: 120,
      sortable: false,
      renderCell: (params) => (
        <Box>
          <Tooltip title="Edit">
            <IconButton
              size="small"
              onClick={(e) => {
                e.stopPropagation()
                navigate(`/buildings/${params.row.id}/edit`)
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
        title="Buildings"
        subtitle="Manage all registered buildings"
        actions={
          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={() => navigate('/buildings/new')}
          >
            Add Building
          </Button>
        }
      />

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
        onAdd={() => navigate('/buildings/new')}
        addLabel="Add Building"
        onRowClick={(params: GridRowParams) => navigate(`/buildings/${params.row.id}`)}
        emptyMessage="No buildings found. Add your first building."
      />

      <ConfirmDialog
        open={!!deleteId}
        title="Delete Building"
        message="Are you sure you want to delete this building? This action cannot be undone and will remove all associated data."
        onConfirm={() => {
          if (deleteId) {
            deleteMutation.mutate(deleteId, {
              onSettled: () => setDeleteId(null),
            })
          }
        }}
        onCancel={() => setDeleteId(null)}
        loading={deleteMutation.isPending}
      />
    </Box>
  )
}

export default BuildingListPage
