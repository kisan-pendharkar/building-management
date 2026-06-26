import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Button, IconButton, Tooltip, Box, Stack, FormControl, InputLabel, Select,
  MenuItem, Typography, Chip,
} from '@mui/material'
import { GridColDef, GridRowParams } from '@mui/x-data-grid'
import AddIcon from '@mui/icons-material/Add'
import EditIcon from '@mui/icons-material/Edit'
import DeleteIcon from '@mui/icons-material/Delete'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import CancelIcon from '@mui/icons-material/Cancel'
import PageHeader from '@/components/common/PageHeader'
import DataTable from '@/components/common/DataTable'
import ConfirmDialog from '@/components/common/ConfirmDialog'
import StatusChip from '@/components/common/StatusChip'
import { useExpenses, useDeleteExpense, useApproveExpense, useRejectExpense } from '@/hooks/useExpenses'
import { useBuildings } from '@/hooks/useBuildings'
import { formatCurrency, formatDate } from '@/utils/formatters'
import { EXPENSE_CATEGORIES } from '@/utils/constants'
import type { ExpenseCategory } from '@/types/expense.types'
import { useAuthStore } from '@/store/authStore'
import { ROLES } from '@/utils/constants'

const ExpenseListPage = () => {
  const navigate = useNavigate()
  const { user } = useAuthStore()
  const isAdmin = user?.role_name === ROLES.ADMIN || user?.role_name === ROLES.SUPERADMIN
  const [page, setPage] = useState(0)
  const [pageSize, setPageSize] = useState(25)
  const [search, setSearch] = useState('')
  const [buildingFilter, setBuildingFilter] = useState('')
  const [categoryFilter, setCategoryFilter] = useState('')
  const [deleteId, setDeleteId] = useState<string | null>(null)

  const { data, isLoading } = useExpenses({
    page: page + 1, page_size: pageSize, search,
    building_id: buildingFilter || undefined,
    category: categoryFilter as ExpenseCategory || undefined,
  })
  const deleteMutation = useDeleteExpense()
  const approveMutation = useApproveExpense()
  const rejectMutation = useRejectExpense()
  const { data: buildingsData } = useBuildings({ page_size: 100 })

  const totalAmount = data?.items.reduce((sum, e) => sum + e.amount, 0) ?? 0

  const columns: GridColDef[] = [
    { field: 'title', headerName: 'Title', flex: 1.5, minWidth: 160 },
    {
      field: 'category',
      headerName: 'Category',
      width: 140,
      renderCell: (params) => (
        <Chip
          label={EXPENSE_CATEGORIES.find((c) => c.value === params.value)?.label || params.value}
          size="small"
          variant="outlined"
          color="primary"
        />
      ),
    },
    {
      field: 'amount',
      headerName: 'Amount',
      width: 130,
      renderCell: (params) => (
        <Typography variant="body2" fontWeight={600}>
          {formatCurrency(params.value as number)}
        </Typography>
      ),
    },
    {
      field: 'expense_date',
      headerName: 'Date',
      width: 120,
      renderCell: (params) => formatDate(params.value as string),
    },
    { field: 'vendor_name', headerName: 'Vendor', flex: 1, minWidth: 130, renderCell: (params) => params.value || '-' },
    {
      field: 'status',
      headerName: 'Status',
      width: 110,
      renderCell: (params) => <StatusChip status={params.value as string} />,
    },
    {
      field: 'actions',
      headerName: 'Actions',
      width: 150,
      sortable: false,
      renderCell: (params) => (
        <Box>
          {isAdmin && params.row.status === 'pending' && (
            <>
              <Tooltip title="Approve">
                <IconButton size="small" color="success" onClick={(e) => { e.stopPropagation(); approveMutation.mutate(params.row.id) }}>
                  <CheckCircleIcon fontSize="small" />
                </IconButton>
              </Tooltip>
              <Tooltip title="Reject">
                <IconButton size="small" color="error" onClick={(e) => { e.stopPropagation(); rejectMutation.mutate({ id: params.row.id, reason: 'Rejected' }) }}>
                  <CancelIcon fontSize="small" />
                </IconButton>
              </Tooltip>
            </>
          )}
          <Tooltip title="Edit">
            <IconButton size="small" onClick={(e) => { e.stopPropagation(); navigate(`/expenses/${params.row.id}/edit`) }}>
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
        title="Expenses"
        subtitle={`Total: ${formatCurrency(totalAmount)}`}
        actions={
          <Button variant="contained" startIcon={<AddIcon />} onClick={() => navigate('/expenses/new')}>
            Add Expense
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
            {EXPENSE_CATEGORIES.map((c) => <MenuItem key={c.value} value={c.value}>{c.label}</MenuItem>)}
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
        onRowClick={(params: GridRowParams) => navigate(`/expenses/${params.row.id}/edit`)}
        emptyMessage="No expenses found."
      />

      <ConfirmDialog
        open={!!deleteId}
        title="Delete Expense"
        message="Are you sure you want to delete this expense record?"
        onConfirm={() => {
          if (deleteId) deleteMutation.mutate(deleteId, { onSettled: () => setDeleteId(null) })
        }}
        onCancel={() => setDeleteId(null)}
        loading={deleteMutation.isPending}
      />
    </Box>
  )
}

export default ExpenseListPage
