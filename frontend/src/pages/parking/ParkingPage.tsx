import { useState } from 'react'
import {
  Box, Card, CardContent, Chip, FormControl, Grid, InputLabel, MenuItem,
  Select, Stack, Tab, Tabs, Tooltip, Typography, Button,
} from '@mui/material'
import { GridColDef } from '@mui/x-data-grid'
import DirectionsCarIcon from '@mui/icons-material/DirectionsCar'
import TwoWheelerIcon from '@mui/icons-material/TwoWheeler'
import LocalParkingIcon from '@mui/icons-material/LocalParking'
import PageHeader from '@/components/common/PageHeader'
import DataTable from '@/components/common/DataTable'
import StatusChip from '@/components/common/StatusChip'
import { useParkingSlots, useParkingAllocations, useParkingSummary } from '@/hooks/useParking'
import { useBuildings } from '@/hooks/useBuildings'
import { formatDate } from '@/utils/formatters'
import type { ParkingSlotType } from '@/types/parking.types'

const SLOT_STATUS_COLORS: Record<string, string> = {
  available: '#4CAF50',
  occupied: '#F44336',
  reserved: '#FF9800',
  blocked: '#9E9E9E',
}

const ParkingPage = () => {
  const [tab, setTab] = useState(0)
  const [buildingId, setBuildingId] = useState('')
  const [slotTypeFilter, setSlotTypeFilter] = useState('')
  const [page, setPage] = useState(0)
  const [pageSize, setPageSize] = useState(25)

  const { data: buildingsData } = useBuildings({ page_size: 100 })
  const { data: slotsData, isLoading: slotsLoading } = useParkingSlots({
    building_id: buildingId || undefined,
    slot_type: slotTypeFilter as ParkingSlotType || undefined,
    page_size: 200,
  })
  const { data: allocationsData, isLoading: allocationsLoading } = useParkingAllocations({
    building_id: buildingId || undefined,
    page: page + 1,
    page_size: pageSize,
  })
  const { data: summary } = useParkingSummary(buildingId)

  const allocationColumns: GridColDef[] = [
    { field: 'slot_number', headerName: 'Slot No', width: 100 },
    { field: 'flat_number', headerName: 'Flat', width: 100 },
    { field: 'member_name', headerName: 'Member', flex: 1, minWidth: 150 },
    { field: 'vehicle_number', headerName: 'Vehicle No', flex: 1, minWidth: 130 },
    { field: 'vehicle_type', headerName: 'Vehicle Type', width: 120 },
    {
      field: 'start_date',
      headerName: 'Since',
      width: 120,
      renderCell: (params) => formatDate(params.value as string),
    },
    {
      field: 'monthly_charge',
      headerName: 'Monthly Charge',
      width: 140,
      renderCell: (params) => `₹${params.value}`,
    },
    {
      field: 'is_active',
      headerName: 'Status',
      width: 100,
      renderCell: (params) => <StatusChip status={params.value ? 'active' : 'inactive'} />,
    },
  ]

  const slots = slotsData?.items ?? []
  const twoWheelerSlots = slots.filter((s) => s.slot_type === 'two_wheeler')
  const fourWheelerSlots = slots.filter((s) => s.slot_type === 'four_wheeler')

  return (
    <Box>
      <PageHeader
        title="Parking"
        subtitle="Manage parking slots and allocations"
      />

      <FormControl size="small" sx={{ minWidth: 200, mb: 3 }}>
        <InputLabel>Select Building</InputLabel>
        <Select value={buildingId} label="Select Building" onChange={(e) => setBuildingId(e.target.value)}>
          <MenuItem value="">All Buildings</MenuItem>
          {buildingsData?.items.map((b) => <MenuItem key={b.id} value={b.id}>{b.name}</MenuItem>)}
        </Select>
      </FormControl>

      {/* Summary Cards */}
      {summary && (
        <Grid container spacing={2} sx={{ mb: 3 }}>
          <Grid item xs={6} sm={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center', p: 2 }}>
                <LocalParkingIcon color="primary" />
                <Typography variant="h4" fontWeight={700}>{summary.total}</Typography>
                <Typography variant="caption" color="text.secondary">Total Slots</Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={6} sm={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center', p: 2 }}>
                <LocalParkingIcon sx={{ color: 'success.main' }} />
                <Typography variant="h4" fontWeight={700} color="success.main">{summary.available}</Typography>
                <Typography variant="caption" color="text.secondary">Available</Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={6} sm={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center', p: 2 }}>
                <DirectionsCarIcon sx={{ color: 'error.main' }} />
                <Typography variant="h4" fontWeight={700} color="error.main">{summary.occupied}</Typography>
                <Typography variant="caption" color="text.secondary">Occupied</Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={6} sm={3}>
            <Card>
              <CardContent sx={{ textAlign: 'center', p: 2 }}>
                <TwoWheelerIcon color="secondary" />
                <Typography variant="h4" fontWeight={700}>{summary.by_type?.two_wheeler?.total ?? 0}</Typography>
                <Typography variant="caption" color="text.secondary">Two Wheeler</Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ mb: 2 }}>
        <Tab label="Parking Slots" />
        <Tab label="Allocations" />
      </Tabs>

      {tab === 0 && (
        <Box>
          <Stack direction="row" spacing={1} sx={{ mb: 2, flexWrap: 'wrap' }}>
            <FormControl size="small" sx={{ minWidth: 150 }}>
              <InputLabel>Slot Type</InputLabel>
              <Select value={slotTypeFilter} label="Slot Type" onChange={(e) => setSlotTypeFilter(e.target.value)}>
                <MenuItem value="">All Types</MenuItem>
                <MenuItem value="two_wheeler">Two Wheeler</MenuItem>
                <MenuItem value="four_wheeler">Four Wheeler</MenuItem>
                <MenuItem value="handicapped">Handicapped</MenuItem>
              </Select>
            </FormControl>
            <Box sx={{ display: 'flex', gap: 1, alignItems: 'center', ml: 2 }}>
              {Object.entries(SLOT_STATUS_COLORS).map(([status, color]) => (
                <Box key={status} sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                  <Box sx={{ width: 12, height: 12, borderRadius: 0.5, bgcolor: color }} />
                  <Typography variant="caption" sx={{ textTransform: 'capitalize' }}>{status}</Typography>
                </Box>
              ))}
            </Box>
          </Stack>

          {slotsLoading ? (
            <Typography>Loading slots...</Typography>
          ) : slots.length === 0 ? (
            <Typography color="text.secondary" align="center" sx={{ py: 4 }}>
              No parking slots found.
            </Typography>
          ) : (
            <Box>
              {['four_wheeler', 'two_wheeler', 'handicapped', 'reserved'].map((type) => {
                const typeSlots = slots.filter((s) => s.slot_type === type)
                if (typeSlots.length === 0) return null
                return (
                  <Box key={type} sx={{ mb: 3 }}>
                    <Typography variant="subtitle2" fontWeight={600} sx={{ mb: 1.5, textTransform: 'capitalize' }}>
                      {type.replace('_', ' ')} ({typeSlots.length} slots)
                    </Typography>
                    <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                      {typeSlots.map((slot) => (
                        <Tooltip
                          key={slot.id}
                          title={
                            slot.current_allocation
                              ? `${slot.current_allocation.member_name} - ${slot.current_allocation.vehicle_number}`
                              : 'Available'
                          }
                        >
                          <Box
                            sx={{
                              width: 72,
                              height: 48,
                              display: 'flex',
                              flexDirection: 'column',
                              alignItems: 'center',
                              justifyContent: 'center',
                              borderRadius: 1,
                              bgcolor: SLOT_STATUS_COLORS[slot.status] + '20',
                              border: '2px solid',
                              borderColor: SLOT_STATUS_COLORS[slot.status],
                              cursor: 'pointer',
                            }}
                          >
                            <Typography variant="caption" fontWeight={700} sx={{ color: SLOT_STATUS_COLORS[slot.status] }}>
                              {slot.slot_number}
                            </Typography>
                            <Typography variant="caption" sx={{ fontSize: 10, color: SLOT_STATUS_COLORS[slot.status] }}>
                              {slot.status}
                            </Typography>
                          </Box>
                        </Tooltip>
                      ))}
                    </Box>
                  </Box>
                )
              })}
            </Box>
          )}
        </Box>
      )}

      {tab === 1 && (
        <DataTable
          columns={allocationColumns}
          rows={(allocationsData?.items ?? []) as unknown as Record<string, unknown>[]}
          loading={allocationsLoading}
          total={allocationsData?.total}
          page={page}
          pageSize={pageSize}
          onPageChange={setPage}
          onPageSizeChange={setPageSize}
          emptyMessage="No parking allocations found."
        />
      )}
    </Box>
  )
}

export default ParkingPage
