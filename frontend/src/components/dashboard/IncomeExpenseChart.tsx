import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js'
import { Bar } from 'react-chartjs-2'
import { Card, CardContent, CardHeader, Divider, Box, Skeleton } from '@mui/material'
import type { MonthlyFinancialData } from '@/types/dashboard.types'

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend)

interface IncomeExpenseChartProps {
  data?: MonthlyFinancialData[]
  loading?: boolean
}

const IncomeExpenseChart = ({ data = [], loading = false }: IncomeExpenseChartProps) => {
  const chartData = {
    labels: data.map((d) => d.month),
    datasets: [
      {
        label: 'Income',
        data: data.map((d) => d.income),
        backgroundColor: 'rgba(46, 125, 50, 0.8)',
        borderColor: '#2E7D32',
        borderWidth: 1,
        borderRadius: 4,
      },
      {
        label: 'Expenses',
        data: data.map((d) => d.expenses),
        backgroundColor: 'rgba(198, 40, 40, 0.8)',
        borderColor: '#C62828',
        borderWidth: 1,
        borderRadius: 4,
      },
    ],
  }

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top' as const,
      },
      tooltip: {
        callbacks: {
          label: (context: { dataset: { label?: string }; parsed: { y: number } }) => {
            const value = context.parsed.y
            return `${context.dataset.label}: ₹${value.toLocaleString('en-IN')}`
          },
        },
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        ticks: {
          callback: (value: string | number) => {
            const num = typeof value === 'string' ? parseFloat(value) : value
            return `₹${(num / 1000).toFixed(0)}K`
          },
        },
      },
    },
  }

  return (
    <Card sx={{ height: '100%' }}>
      <CardHeader title="Income vs Expenses" subheader="Last 6 months" />
      <Divider />
      <CardContent>
        {loading ? (
          <Skeleton variant="rectangular" height={280} />
        ) : (
          <Box sx={{ height: 280 }}>
            <Bar data={chartData} options={options} />
          </Box>
        )}
      </CardContent>
    </Card>
  )
}

export default IncomeExpenseChart
