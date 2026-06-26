import { Chip, ChipProps } from '@mui/material'

interface StatusChipProps {
  status: string
  size?: ChipProps['size']
}

type ChipColor = 'success' | 'warning' | 'error' | 'default' | 'primary' | 'secondary' | 'info'

const getStatusColor = (status: string): ChipColor => {
  const lower = status.toLowerCase()
  const successStatuses = ['paid', 'active', 'resolved', 'published', 'approved', 'checked_out']
  const warningStatuses = ['pending', 'open', 'in_progress', 'on_leave', 'draft']
  const errorStatuses = ['overdue', 'rejected', 'closed', 'terminated', 'inactive']
  const defaultStatuses = ['vacant', 'draft', 'expired']

  if (successStatuses.includes(lower)) return 'success'
  if (warningStatuses.includes(lower)) return 'warning'
  if (errorStatuses.includes(lower)) return 'error'
  if (defaultStatuses.includes(lower)) return 'default'
  return 'default'
}

const getStatusLabel = (status: string): string => {
  return status
    .split('_')
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ')
}

const StatusChip = ({ status, size = 'small' }: StatusChipProps) => {
  return (
    <Chip
      label={getStatusLabel(status)}
      color={getStatusColor(status)}
      size={size}
      variant="filled"
      sx={{ fontWeight: 500 }}
    />
  )
}

export default StatusChip
