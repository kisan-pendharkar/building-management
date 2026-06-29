import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js'
import { Doughnut } from 'react-chartjs-2'
import { Card, CardContent, CardHeader, Divider, Box, Skeleton, Typography, Grid } from '@mui/material'
import type { ComplaintStatusData } from '@/types/dashboard.types'

ChartJS.register(ArcElement, Tooltip, Legend)

interface ComplaintStatusChartProps {
  data?: ComplaintStatusData
  loading?: boolean
}

const ComplaintStatusChart = ({ data, loading = false }: ComplaintStatusChartProps) => {
  const total = data ? data.open + data.in_progress + data.resolved + data.closed : 0

  const chartData = {
    labels: ['Open', 'In Progress', 'Resolved', 'Closed'],
    datasets: [
      {
        data: data ? [data.open, data.in_progress, data.resolved, data.closed] : [0, 0, 0, 0],
        backgroundColor: ['#EF5350', '#FF9800', '#4CAF50', '#9E9E9E'],
        borderColor: ['#C62828', '#F57C00', '#2E7D32', '#757575'],
        borderWidth: 2,
      },
    ],
  }

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'bottom' as const,
        labels: {
          padding: 16,
          usePointStyle: true,
        },
      },
      tooltip: {
        callbacks: {
          label: (context: { label?: string; parsed: number; dataset: { data: number[] } }) => {
            const value = context.parsed
            const percentage = total > 0 ? ((value / total) * 100).toFixed(1) : 0
            return `${context.label}: ${value} (${percentage}%)`
          },
        },
      },
    },
    cutout: '65%',
  }

  const legendItems = [
    { label: 'Open', value: data?.open ?? 0, color: '#EF5350' },
    { label: 'In Progress', value: data?.in_progress ?? 0, color: '#FF9800' },
    { label: 'Resolved', value: data?.resolved ?? 0, color: '#4CAF50' },
    { label: 'Closed', value: data?.closed ?? 0, color: '#9E9E9E' },
  ]

  return (
    <Card sx={{ height: '100%' }}>
      <CardHeader title="Complaint Status" subheader={`Total: ${total} complaints`} />
      <Divider />
      <CardContent>
        {loading ? (
          <Skeleton variant="circular" width={200} height={200} sx={{ mx: 'auto' }} />
        ) : (
          <>
            <Box sx={{ height: 200, position: 'relative' }}>
              <Doughnut data={chartData} options={options} />
              <Box
                sx={{
                  position: 'absolute',
                  top: '50%',
                  left: '50%',
                  transform: 'translate(-50%, -65%)',
                  textAlign: 'center',
                }}
              >
                <Typography variant="h4" fontWeight={700}>
                  {total}
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  Total
                </Typography>
              </Box>
            </Box>
            <Grid container spacing={1} sx={{ mt: 2 }}>
              {legendItems.map((item) => (
                <Grid item xs={6} key={item.label}>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <Box
                      sx={{
                        width: 10,
                        height: 10,
                        borderRadius: '50%',
                        bgcolor: item.color,
                        flexShrink: 0,
                      }}
                    />
                    <Typography variant="caption" color="text.secondary">
                      {item.label}:{' '}
                      <Typography component="span" variant="caption" fontWeight={600} color="text.primary">
                        {item.value}
                      </Typography>
                    </Typography>
                  </Box>
                </Grid>
              ))}
            </Grid>
          </>
        )}
      </CardContent>
    </Card>
  )
}

export default ComplaintStatusChart
