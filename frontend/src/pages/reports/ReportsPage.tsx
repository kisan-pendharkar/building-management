import { useState } from 'react'
import {
  Box, Button, Card, CardContent, CardHeader, Divider, FormControl,
  Grid, InputLabel, MenuItem, Select, Stack, Tab, Tabs, Typography,
  CircularProgress,
} from '@mui/material'
import {
  Chart as ChartJS, CategoryScale, LinearScale, BarElement, ArcElement,
  Title, Tooltip, Legend,
} from 'chart.js'
import { Bar, Doughnut } from 'react-chartjs-2'
import { GridColDef } from '@mui/x-data-grid'
import AssessmentIcon from '@mui/icons-material/Assessment'
import PictureAsPdfIcon from '@mui/icons-material/PictureAsPdf'
import GridOnIcon from '@mui/icons-material/GridOn'
import TableChartIcon from '@mui/icons-material/TableChart'
import PageHeader from '@/components/common/PageHeader'
import DataTable from '@/components/common/DataTable'
import { useFinancialReport, useMaintenanceReport, useOccupancyReport, useComplaintReport, useExportReport } from '@/hooks/useReports'
import { useBuildings } from '@/hooks/useBuildings'
import { formatCurrency } from '@/utils/formatters'

ChartJS.register(CategoryScale, LinearScale, BarElement, ArcElement, Title, Tooltip, Legend)

const getDefaultDates = () => {
  const end = new Date()
  const start = new Date()
  start.setMonth(start.getMonth() - 6)
  return {
    start: start.toISOString().split('T')[0],
    end: end.toISOString().split('T')[0],
  }
}

const ReportsPage = () => {
  const [tab, setTab] = useState(0)
  const [buildingId, setBuildingId] = useState('')
  const [dates, setDates] = useState(getDefaultDates())
  const [applyParams, setApplyParams] = useState({ ...getDefaultDates(), building_id: '' })

  const { data: buildingsData } = useBuildings({ page_size: 100 })
  const exportMutation = useExportReport()

  const reportParams = {
    start_date: applyParams.start,
    end_date: applyParams.end,
    building_id: applyParams.building_id || undefined,
  }

  const { data: financialData, isLoading: financialLoading } = useFinancialReport(reportParams)
  const { data: maintenanceData, isLoading: maintenanceLoading } = useMaintenanceReport(reportParams)
  const { data: occupancyData, isLoading: occupancyLoading } = useOccupancyReport(reportParams)
  const { data: complaintData, isLoading: complaintLoading } = useComplaintReport(reportParams)

  const handleGenerate = () => {
    setApplyParams({ start: dates.start, end: dates.end, building_id: buildingId })
  }

  const handleExport = (format: 'pdf' | 'excel' | 'csv') => {
    const typeMap = ['financial', 'maintenance', 'occupancy', 'complaints']
    exportMutation.mutate({ reportType: typeMap[tab], format, params: reportParams })
  }

  const tabTypes = ['Financial', 'Maintenance', 'Occupancy', 'Complaints']

  const financialChartData = financialData ? {
    labels: financialData.monthly_data.map((d) => d.month),
    datasets: [
      { label: 'Income', data: financialData.monthly_data.map((d) => d.income), backgroundColor: 'rgba(46,125,50,0.8)', borderColor: '#2E7D32', borderWidth: 1, borderRadius: 4 },
      { label: 'Expenses', data: financialData.monthly_data.map((d) => d.expenses), backgroundColor: 'rgba(198,40,40,0.8)', borderColor: '#C62828', borderWidth: 1, borderRadius: 4 },
    ],
  } : null

  const occupancyChartData = occupancyData ? {
    labels: occupancyData.building_wise.map((b) => b.building),
    datasets: [
      { label: 'Occupied', data: occupancyData.building_wise.map((b) => b.occupied), backgroundColor: 'rgba(46,125,50,0.8)', borderRadius: 4 },
      { label: 'Vacant', data: occupancyData.building_wise.map((b) => b.vacant), backgroundColor: 'rgba(198,40,40,0.5)', borderRadius: 4 },
    ],
  } : null

  const complaintDoughnutData = complaintData ? {
    labels: Object.keys(complaintData.by_status),
    datasets: [{
      data: Object.values(complaintData.by_status),
      backgroundColor: ['#EF5350', '#FF9800', '#4CAF50', '#9E9E9E'],
      borderWidth: 2,
    }],
  } : null

  const maintenanceChartData = maintenanceData ? {
    labels: maintenanceData.monthly_data.map((d) => d.month),
    datasets: [
      { label: 'Billed', data: maintenanceData.monthly_data.map((d) => d.billed), backgroundColor: 'rgba(21,101,192,0.8)', borderRadius: 4 },
      { label: 'Collected', data: maintenanceData.monthly_data.map((d) => d.collected), backgroundColor: 'rgba(46,125,50,0.8)', borderRadius: 4 },
    ],
  } : null

  const occupancyColumns: GridColDef[] = [
    { field: 'building', headerName: 'Building', flex: 1, minWidth: 150 },
    { field: 'total', headerName: 'Total Flats', width: 120, type: 'number' },
    { field: 'occupied', headerName: 'Occupied', width: 110, type: 'number' },
    { field: 'vacant', headerName: 'Vacant', width: 100, type: 'number' },
    {
      field: 'rate',
      headerName: 'Occupancy Rate',
      width: 140,
      renderCell: (params) => {
        const row = params.row as { occupied: number; total: number }
        return `${((row.occupied / row.total) * 100).toFixed(1)}%`
      },
    },
  ]

  return (
    <Box>
      <PageHeader title="Reports" subtitle="Generate and export detailed reports" />

      {/* Controls */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} alignItems={{ sm: 'center' }} flexWrap="wrap">
            <FormControl size="small" sx={{ minWidth: 200 }}>
              <InputLabel>Building</InputLabel>
              <Select value={buildingId} label="Building" onChange={(e) => setBuildingId(e.target.value)}>
                <MenuItem value="">All Buildings</MenuItem>
                {buildingsData?.items.map((b) => <MenuItem key={b.id} value={b.id}>{b.name}</MenuItem>)}
              </Select>
            </FormControl>
            <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
              <input
                type="date"
                value={dates.start}
                onChange={(e) => setDates({ ...dates, start: e.target.value })}
                style={{ padding: '8px 12px', borderRadius: 8, border: '1px solid #ccc', fontSize: 13 }}
              />
              <Typography variant="body2" color="text.secondary">to</Typography>
              <input
                type="date"
                value={dates.end}
                onChange={(e) => setDates({ ...dates, end: e.target.value })}
                style={{ padding: '8px 12px', borderRadius: 8, border: '1px solid #ccc', fontSize: 13 }}
              />
            </Box>
            <Button variant="contained" startIcon={<AssessmentIcon />} onClick={handleGenerate}>
              Generate Report
            </Button>
            <Box sx={{ flexGrow: 1 }} />
            <Stack direction="row" spacing={1}>
              <Button size="small" variant="outlined" startIcon={<PictureAsPdfIcon />} onClick={() => handleExport('pdf')}>
                PDF
              </Button>
              <Button size="small" variant="outlined" startIcon={<GridOnIcon />} onClick={() => handleExport('excel')}>
                Excel
              </Button>
              <Button size="small" variant="outlined" startIcon={<TableChartIcon />} onClick={() => handleExport('csv')}>
                CSV
              </Button>
            </Stack>
          </Stack>
        </CardContent>
      </Card>

      <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ mb: 3 }}>
        {tabTypes.map((t) => <Tab key={t} label={t} />)}
      </Tabs>

      {/* Financial Report */}
      {tab === 0 && (
        <Box>
          {financialLoading ? <CircularProgress /> : financialData ? (
            <>
              <Grid container spacing={2} sx={{ mb: 3 }}>
                {[
                  { label: 'Total Income', value: formatCurrency(financialData.total_income), color: '#2E7D32' },
                  { label: 'Total Expenses', value: formatCurrency(financialData.total_expenses), color: '#C62828' },
                  { label: 'Net Balance', value: formatCurrency(financialData.net_balance), color: financialData.net_balance >= 0 ? '#2E7D32' : '#C62828' },
                ].map((card) => (
                  <Grid item xs={12} sm={4} key={card.label}>
                    <Card>
                      <CardContent sx={{ textAlign: 'center' }}>
                        <Typography variant="h5" fontWeight={700} color={card.color}>{card.value}</Typography>
                        <Typography variant="body2" color="text.secondary">{card.label}</Typography>
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
              </Grid>
              {financialChartData && (
                <Card>
                  <CardHeader title="Monthly Income vs Expenses" />
                  <Divider />
                  <CardContent>
                    <Box sx={{ height: 300 }}>
                      <Bar data={financialChartData} options={{ responsive: true, maintainAspectRatio: false }} />
                    </Box>
                  </CardContent>
                </Card>
              )}
            </>
          ) : (
            <Typography color="text.secondary" align="center" sx={{ py: 6 }}>
              Click "Generate Report" to view financial data.
            </Typography>
          )}
        </Box>
      )}

      {/* Maintenance Report */}
      {tab === 1 && (
        <Box>
          {maintenanceLoading ? <CircularProgress /> : maintenanceData ? (
            <>
              <Grid container spacing={2} sx={{ mb: 3 }}>
                {[
                  { label: 'Total Billed', value: formatCurrency(maintenanceData.total_billed) },
                  { label: 'Total Collected', value: formatCurrency(maintenanceData.total_collected), color: '#2E7D32' },
                  { label: 'Collection Rate', value: `${maintenanceData.collection_rate.toFixed(1)}%` },
                  { label: 'Overdue Bills', value: maintenanceData.overdue_count, color: '#C62828' },
                ].map((card) => (
                  <Grid item xs={6} sm={3} key={card.label}>
                    <Card>
                      <CardContent sx={{ textAlign: 'center' }}>
                        <Typography variant="h5" fontWeight={700} color={(card as { color?: string }).color}>{card.value}</Typography>
                        <Typography variant="body2" color="text.secondary">{card.label}</Typography>
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
              </Grid>
              {maintenanceChartData && (
                <Card>
                  <CardHeader title="Monthly Billed vs Collected" />
                  <Divider />
                  <CardContent>
                    <Box sx={{ height: 300 }}>
                      <Bar data={maintenanceChartData} options={{ responsive: true, maintainAspectRatio: false }} />
                    </Box>
                  </CardContent>
                </Card>
              )}
            </>
          ) : (
            <Typography color="text.secondary" align="center" sx={{ py: 6 }}>Click "Generate Report"</Typography>
          )}
        </Box>
      )}

      {/* Occupancy Report */}
      {tab === 2 && (
        <Box>
          {occupancyLoading ? <CircularProgress /> : occupancyData ? (
            <>
              <Grid container spacing={2} sx={{ mb: 3 }}>
                {[
                  { label: 'Total Flats', value: occupancyData.total_flats },
                  { label: 'Occupied', value: occupancyData.occupied_flats, color: '#2E7D32' },
                  { label: 'Vacant', value: occupancyData.vacant_flats, color: '#C62828' },
                  { label: 'Occupancy Rate', value: `${occupancyData.occupancy_rate.toFixed(1)}%`, color: '#1565C0' },
                ].map((card) => (
                  <Grid item xs={6} sm={3} key={card.label}>
                    <Card>
                      <CardContent sx={{ textAlign: 'center' }}>
                        <Typography variant="h5" fontWeight={700} color={(card as { color?: string }).color}>{card.value}</Typography>
                        <Typography variant="body2" color="text.secondary">{card.label}</Typography>
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
              </Grid>
              {occupancyChartData && (
                <Card sx={{ mb: 3 }}>
                  <CardHeader title="Occupancy by Building" />
                  <Divider />
                  <CardContent>
                    <Box sx={{ height: 300 }}>
                      <Bar data={occupancyChartData} options={{ responsive: true, maintainAspectRatio: false, scales: { x: { stacked: true }, y: { stacked: true } } }} />
                    </Box>
                  </CardContent>
                </Card>
              )}
              <DataTable
                columns={occupancyColumns}
                rows={occupancyData.building_wise.map((r, i) => ({ ...r, id: i }))}
                hideToolbar
                emptyMessage="No occupancy data"
              />
            </>
          ) : (
            <Typography color="text.secondary" align="center" sx={{ py: 6 }}>Click "Generate Report"</Typography>
          )}
        </Box>
      )}

      {/* Complaints Report */}
      {tab === 3 && (
        <Box>
          {complaintLoading ? <CircularProgress /> : complaintData ? (
            <>
              <Grid container spacing={2} sx={{ mb: 3 }}>
                {[
                  { label: 'Total Complaints', value: complaintData.total_complaints },
                  { label: 'Resolved', value: complaintData.resolved_count, color: '#2E7D32' },
                  { label: 'Open', value: complaintData.open_count, color: '#C62828' },
                  { label: 'Avg Resolution', value: `${complaintData.avg_resolution_days.toFixed(1)} days`, color: '#1565C0' },
                ].map((card) => (
                  <Grid item xs={6} sm={3} key={card.label}>
                    <Card>
                      <CardContent sx={{ textAlign: 'center' }}>
                        <Typography variant="h5" fontWeight={700} color={(card as { color?: string }).color}>{card.value}</Typography>
                        <Typography variant="body2" color="text.secondary">{card.label}</Typography>
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
              </Grid>
              {complaintDoughnutData && (
                <Grid container spacing={3}>
                  <Grid item xs={12} md={5}>
                    <Card>
                      <CardHeader title="Complaints by Status" />
                      <Divider />
                      <CardContent>
                        <Box sx={{ height: 280, display: 'flex', justifyContent: 'center' }}>
                          <Doughnut data={complaintDoughnutData} options={{ maintainAspectRatio: false }} />
                        </Box>
                      </CardContent>
                    </Card>
                  </Grid>
                  <Grid item xs={12} md={7}>
                    <Card>
                      <CardHeader title="Complaints by Category" />
                      <Divider />
                      <CardContent>
                        <Box sx={{ height: 280 }}>
                          <Bar
                            data={{
                              labels: Object.keys(complaintData.by_category),
                              datasets: [{ label: 'Count', data: Object.values(complaintData.by_category), backgroundColor: 'rgba(21,101,192,0.8)', borderRadius: 4 }],
                            }}
                            options={{ responsive: true, maintainAspectRatio: false }}
                          />
                        </Box>
                      </CardContent>
                    </Card>
                  </Grid>
                </Grid>
              )}
            </>
          ) : (
            <Typography color="text.secondary" align="center" sx={{ py: 6 }}>Click "Generate Report"</Typography>
          )}
        </Box>
      )}
    </Box>
  )
}

export default ReportsPage
