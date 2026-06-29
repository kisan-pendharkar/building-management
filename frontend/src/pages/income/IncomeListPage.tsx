import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Button, IconButton, Tooltip, Box, Stack, FormControl, InputLabel, Select,
  MenuItem, Typography, Chip,
} from '@mui/material'
import { GridColDef, GridRowParams } from '@mui/x-data-grid'
import AddIcon from '@mui/icons-material/Add'
import DeleteIcon from '@mui/icons-material/Delete'
import PageHeader from '@/components/common/PageHeader'
import DataTable from '@/components/common/DataTable'
import ConfirmDialog from '@/components/common/ConfirmDialog'
import { useIncomes, useDeleteIncome } from '@/hooks/useIncome'
import { useBuildings } from '@/hooks/useBuildings'
import { formatCurrency, formatDate } from '@/utils/formatters'
import { INCOME_CATEGORIES } from '@/utils/constants'
import type { IncomeCategory } from '@/types/income.types'

const IncomeListPage = () => {
  const navigate = useNavigate()
  const [page, setPage] = useState(0)
  const [pageSize, setPageSize] = useState(25)
  const [search, setSearch] = useState('')
  const [buildingFilter, setBuildingFilter] = useState('')
  const [categoryFilter, setCategoryFilter] = useState('')
  const [deleteId, setDeleteId] = useState<string | null>(null)

  const { data, isLoading } = useIncomes({
    page: page + 1, page_size: pageSize, search,
    building_id: buildingFilter || undefined,
    category: categoryFilter as IncomeCategory || undefined,
  })
  const deleteMutation = useDeleteIncome()
  const { data: buildingsData } = useBuildings({ page_size: 100 })

  const totalAmount = data?.items.reduce((sum, i) => sum + i.amount, 0) ?? 0

  const columns: GridColDef[] = [
    { field: 'title', headerName: 'Title', flex: 1.5, minWidth: 160 },
    {
      field: 'category',
      headerName: 'Category',
      width: 130,
      renderCell: (params) => (
        <Chip
          label={INCOME_CATEGORIES.find((c) => c.value === params.value)?.label || params.value}
          size="small"
          variant="outlined"
          color="success"
        />
      ),
    },
    {
      field: 'amount',
      headerName: 'Amount',
      width: 130,
      renderCell: (params) => (
        <Typography variant="body2" fontWeight={600} color="success.main">
          {formatCurrency(params.value as number)}
        </Typography>
      ),
    },
    {
      field: 'income_date',
      headerName: 'Date',
      width: 120,
      renderCell: (params) => formatDate(params.value as string),
    },
    { field: 'member_name', headerName: 'Member', flex: 1, minWidth: 130, renderCell: (params) => params.value || '-' },
    { field: 'building_name', headerName: 'Building', flex: 1, minWidth: 140 },
    {
      field: 'actions',
      headerName: 'Actions',
      width: 90,
      sortable: false,
      renderCell: (params) => (
        <Tooltip title="Delete">
          <IconButton
            size="small"
            color="error"
            onClick={(e) => { e.stopPropagation(); setDeleteId(params.row.id) }}
          >
            <DeleteIcon fontSize="small" />
          </IconButton>
        </Tooltip>
      ),
    },
  ]

  return (
    <Box>
      <PageHeader
        title="Income"
        subtitle={`Total: ${formatCurrency(totalAmount)}`}
        actions={
          <Button variant="contained" startIcon={<AddIcon />} onClick={() => navigate('/income/new')}>
            Add Income
          </Button>
        }
      />

      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} sx={{ mb: 2 }}>
        <FormControl size="small" sx={{ minWidth: 160 }}>
          <InputLabel>Building</InputLabel>
          <Select value={buildingFilter} label="Building" onChange={(e) => setBuildingFilter(e.target.value)}>
            <MenuItem value="">All Buildings</MenuItem>
            {buildingsData?.items.map((b) => <MenuItem key={b.id} value={b.id}>{b.name}</MenuItem>)}
          </Select>
        </FormControl>
        <FormControl size="small" sx={{ minWidth: 160 }}>
          <InputLabel>Category</InputLabel>
          <Select value={categoryFilter} label="Category" onChange={(e) => setCategoryFilter(e.target.value)}>
            <MenuItem value="">All Categories</MenuItem>
            {INCOME_CATEGORIES.map((c) => <MenuItem key={c.value} value={c.value}>{c.label}</MenuItem>)}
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
        onAdd={() => navigate('/income/new')}
        addLabel="Add Income"
        onRowClick={(params: GridRowParams) => navigate(`/income/${params.row.id}`)}
        emptyMessage="No income records found."
      />

      <ConfirmDialog
        open={!!deleteId}
        title="Delete Income Record"
        message="Are you sure you want to delete this income record?"
        onConfirm={() => {
          if (deleteId) deleteMutation.mutate(deleteId, { onSettled: () => setDeleteId(null) })
        }}
        onCancel={() => setDeleteId(null)}
        loading={deleteMutation.isPending}
      />
    </Box>
  )
}

export default IncomeListPage
