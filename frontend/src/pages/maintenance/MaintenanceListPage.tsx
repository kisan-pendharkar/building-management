import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Button, IconButton, Tooltip, Box, Stack, FormControl, InputLabel, Select,
  MenuItem, Dialog, DialogTitle, DialogContent, DialogActions, TextField,
  Typography, CircularProgress,
} from '@mui/material'
import { GridColDef } from '@mui/x-data-grid'
import AddIcon from '@mui/icons-material/Add'
import PaymentIcon from '@mui/icons-material/Payment'
import DownloadIcon from '@mui/icons-material/Download'
import AutorenewIcon from '@mui/icons-material/Autorenew'
import PageHeader from '@/components/common/PageHeader'
import DataTable from '@/components/common/DataTable'
import StatusChip from '@/components/common/StatusChip'
import { useMaintenanceBills, useBulkGenerateBills, useRecordPayment, useDownloadReceipt } from '@/hooks/useMaintenance'
import { useBuildings } from '@/hooks/useBuildings'
import { formatCurrency, formatDate } from '@/utils/formatters'
import { MONTHS } from '@/utils/constants'
import type { MaintenanceStatus } from '@/types/maintenance.types'

const currentYear = new Date().getFullYear()
const YEARS = Array.from({ length: 5 }, (_, i) => currentYear - i)

const MaintenanceListPage = () => {
  const navigate = useNavigate()
  const [page, setPage] = useState(0)
  const [pageSize, setPageSize] = useState(25)
  const [search, setSearch] = useState('')
  const [buildingFilter, setBuildingFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [monthFilter, setMonthFilter] = useState('')
  const [yearFilter, setYearFilter] = useState(String(currentYear))
  const [paymentDialogId, setPaymentDialogId] = useState<string | null>(null)
  const [bulkDialogOpen, setBulkDialogOpen] = useState(false)
  const [bulkForm, setBulkForm] = useState({
    building_id: '',
    month: new Date().getMonth() + 1,
    year: currentYear,
    due_date: '',
  })
  const [paymentForm, setPaymentForm] = useState({
    payment_method: 'cash',
    paid_date: new Date().toISOString().split('T')[0],
    transaction_id: '',
  })

  const { data, isLoading } = useMaintenanceBills({
    page: page + 1, page_size: pageSize, search,
    building_id: buildingFilter || undefined,
    status: statusFilter as MaintenanceStatus || undefined,
    month: monthFilter ? Number(monthFilter) : undefined,
    year: yearFilter ? Number(yearFilter) : undefined,
  })
  const bulkGenerateMutation = useBulkGenerateBills()
  const recordPaymentMutation = useRecordPayment()
  const downloadReceiptMutation = useDownloadReceipt()
  const { data: buildingsData } = useBuildings({ page_size: 100 })

  const columns: GridColDef[] = [
    { field: 'member_name', headerName: 'Member', flex: 1, minWidth: 150 },
    { field: 'flat_number', headerName: 'Flat', width: 90 },
    { field: 'building_name', headerName: 'Building', flex: 1, minWidth: 130 },
    {
      field: 'period',
      headerName: 'Period',
      width: 120,
      renderCell: (params) => `${MONTHS.find((m) => m.value === params.row.month)?.label?.slice(0, 3)} ${params.row.year}`,
    },
    {
      field: 'amount',
      headerName: 'Amount',
      width: 120,
      renderCell: (params) => formatCurrency(params.value as number),
    },
    {
      field: 'total_amount',
      headerName: 'Total',
      width: 130,
      renderCell: (params) => (
        <Typography variant="body2" fontWeight={600}>
          {formatCurrency(params.value as number)}
        </Typography>
      ),
    },
    {
      field: 'due_date',
      headerName: 'Due Date',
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
      width: 130,
      sortable: false,
      renderCell: (params) => (
        <Box>
          {params.row.status !== 'paid' && (
            <Tooltip title="Mark as Paid">
              <IconButton
                size="small"
                color="success"
                onClick={(e) => { e.stopPropagation(); setPaymentDialogId(params.row.id) }}
              >
                <PaymentIcon fontSize="small" />
              </IconButton>
            </Tooltip>
          )}
          {params.row.status === 'paid' && (
            <Tooltip title="Download Receipt">
              <IconButton
                size="small"
                onClick={(e) => { e.stopPropagation(); downloadReceiptMutation.mutate(params.row.id) }}
              >
                <DownloadIcon fontSize="small" />
              </IconButton>
            </Tooltip>
          )}
        </Box>
      ),
    },
  ]

  return (
    <Box>
      <PageHeader
        title="Maintenance"
        subtitle="Track and manage maintenance dues"
        actions={
          <Stack direction="row" spacing={1}>
            <Button variant="outlined" startIcon={<AutorenewIcon />} onClick={() => setBulkDialogOpen(true)}>
              Generate Bills
            </Button>
            <Button variant="contained" startIcon={<AddIcon />} onClick={() => navigate('/maintenance/new')}>
              Add Bill
            </Button>
          </Stack>
        }
      />

      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} sx={{ mb: 2, flexWrap: 'wrap' }}>
        <FormControl size="small" sx={{ minWidth: 160 }}>
          <InputLabel>Building</InputLabel>
          <Select value={buildingFilter} label="Building" onChange={(e) => setBuildingFilter(e.target.value)}>
            <MenuItem value="">All Buildings</MenuItem>
            {buildingsData?.items.map((b) => <MenuItem key={b.id} value={b.id}>{b.name}</MenuItem>)}
          </Select>
        </FormControl>
        <FormControl size="small" sx={{ minWidth: 130 }}>
          <InputLabel>Status</InputLabel>
          <Select value={statusFilter} label="Status" onChange={(e) => setStatusFilter(e.target.value)}>
            <MenuItem value="">All</MenuItem>
            <MenuItem value="pending">Pending</MenuItem>
            <MenuItem value="paid">Paid</MenuItem>
            <MenuItem value="overdue">Overdue</MenuItem>
          </Select>
        </FormControl>
        <FormControl size="small" sx={{ minWidth: 130 }}>
          <InputLabel>Month</InputLabel>
          <Select value={monthFilter} label="Month" onChange={(e) => setMonthFilter(e.target.value)}>
            <MenuItem value="">All Months</MenuItem>
            {MONTHS.map((m) => <MenuItem key={m.value} value={m.value}>{m.label}</MenuItem>)}
          </Select>
        </FormControl>
        <FormControl size="small" sx={{ minWidth: 100 }}>
          <InputLabel>Year</InputLabel>
          <Select value={yearFilter} label="Year" onChange={(e) => setYearFilter(e.target.value)}>
            {YEARS.map((y) => <MenuItem key={y} value={y}>{y}</MenuItem>)}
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
        emptyMessage="No maintenance bills found."
      />

      {/* Payment Dialog */}
      <Dialog open={!!paymentDialogId} onClose={() => setPaymentDialogId(null)} maxWidth="xs" fullWidth>
        <DialogTitle>Record Payment</DialogTitle>
        <DialogContent sx={{ pt: 2 }}>
          <Stack spacing={2} sx={{ mt: 1 }}>
            <FormControl fullWidth size="small">
              <InputLabel>Payment Method</InputLabel>
              <Select
                value={paymentForm.payment_method}
                label="Payment Method"
                onChange={(e) => setPaymentForm({ ...paymentForm, payment_method: e.target.value })}
              >
                <MenuItem value="cash">Cash</MenuItem>
                <MenuItem value="bank_transfer">Bank Transfer</MenuItem>
                <MenuItem value="upi">UPI</MenuItem>
                <MenuItem value="cheque">Cheque</MenuItem>
                <MenuItem value="online">Online</MenuItem>
              </Select>
            </FormControl>
            <TextField
              label="Payment Date"
              type="date"
              size="small"
              fullWidth
              InputLabelProps={{ shrink: true }}
              value={paymentForm.paid_date}
              onChange={(e) => setPaymentForm({ ...paymentForm, paid_date: e.target.value })}
            />
            <TextField
              label="Transaction ID (Optional)"
              size="small"
              fullWidth
              value={paymentForm.transaction_id}
              onChange={(e) => setPaymentForm({ ...paymentForm, transaction_id: e.target.value })}
            />
          </Stack>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button onClick={() => setPaymentDialogId(null)}>Cancel</Button>
          <Button
            variant="contained"
            color="success"
            disabled={recordPaymentMutation.isPending}
            startIcon={recordPaymentMutation.isPending ? <CircularProgress size={14} color="inherit" /> : undefined}
            onClick={() => {
              if (paymentDialogId) {
                recordPaymentMutation.mutate(
                  {
                    id: paymentDialogId,
                    data: {
                      payment_method: paymentForm.payment_method as 'cash',
                      paid_date: paymentForm.paid_date,
                      transaction_id: paymentForm.transaction_id || undefined,
                    },
                  },
                  { onSuccess: () => setPaymentDialogId(null) },
                )
              }
            }}
          >
            Record Payment
          </Button>
        </DialogActions>
      </Dialog>

      {/* Bulk Generate Dialog */}
      <Dialog open={bulkDialogOpen} onClose={() => setBulkDialogOpen(false)} maxWidth="xs" fullWidth>
        <DialogTitle>Generate Maintenance Bills</DialogTitle>
        <DialogContent sx={{ pt: 2 }}>
          <Stack spacing={2} sx={{ mt: 1 }}>
            <FormControl fullWidth size="small">
              <InputLabel>Building *</InputLabel>
              <Select value={bulkForm.building_id} label="Building *" onChange={(e) => setBulkForm({ ...bulkForm, building_id: e.target.value })}>
                {buildingsData?.items.map((b) => <MenuItem key={b.id} value={b.id}>{b.name}</MenuItem>)}
              </Select>
            </FormControl>
            <FormControl fullWidth size="small">
              <InputLabel>Month</InputLabel>
              <Select value={bulkForm.month} label="Month" onChange={(e) => setBulkForm({ ...bulkForm, month: Number(e.target.value) })}>
                {MONTHS.map((m) => <MenuItem key={m.value} value={m.value}>{m.label}</MenuItem>)}
              </Select>
            </FormControl>
            <FormControl fullWidth size="small">
              <InputLabel>Year</InputLabel>
              <Select value={bulkForm.year} label="Year" onChange={(e) => setBulkForm({ ...bulkForm, year: Number(e.target.value) })}>
                {YEARS.map((y) => <MenuItem key={y} value={y}>{y}</MenuItem>)}
              </Select>
            </FormControl>
            <TextField
              label="Due Date *"
              type="date"
              size="small"
              fullWidth
              InputLabelProps={{ shrink: true }}
              value={bulkForm.due_date}
              onChange={(e) => setBulkForm({ ...bulkForm, due_date: e.target.value })}
            />
          </Stack>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button onClick={() => setBulkDialogOpen(false)}>Cancel</Button>
          <Button
            variant="contained"
            disabled={bulkGenerateMutation.isPending || !bulkForm.building_id || !bulkForm.due_date}
            startIcon={bulkGenerateMutation.isPending ? <CircularProgress size={14} color="inherit" /> : undefined}
            onClick={() => {
              bulkGenerateMutation.mutate(bulkForm, { onSuccess: () => setBulkDialogOpen(false) })
            }}
          >
            Generate Bills
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}

export default MaintenanceListPage
