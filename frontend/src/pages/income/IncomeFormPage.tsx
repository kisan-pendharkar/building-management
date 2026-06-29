import { useNavigate } from 'react-router-dom'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import {
  Box, Button, Card, CardContent, CardHeader, CircularProgress, Divider,
  FormControl, FormHelperText, Grid, InputLabel, MenuItem, Select, TextField,
} from '@mui/material'
import SaveIcon from '@mui/icons-material/Save'
import CancelIcon from '@mui/icons-material/Cancel'
import PageHeader from '@/components/common/PageHeader'
import { useCreateIncome } from '@/hooks/useIncome'
import { useBuildings } from '@/hooks/useBuildings'
import { INCOME_CATEGORIES } from '@/utils/constants'
import type { IncomeCreateRequest } from '@/types/income.types'

const schema = z.object({
  building_id: z.string().min(1, 'Building required'),
  title: z.string().min(1, 'Title required'),
  description: z.string().optional(),
  category: z.string().min(1, 'Category required'),
  amount: z.coerce.number().positive('Amount must be positive'),
  income_date: z.string().min(1, 'Date required'),
  payment_method: z.string().optional(),
  reference_number: z.string().optional(),
  notes: z.string().optional(),
})

type FormData = z.infer<typeof schema>

const IncomeFormPage = () => {
  const navigate = useNavigate()
  const createMutation = useCreateIncome()
  const { data: buildingsData } = useBuildings({ page_size: 100 })

  const { register, handleSubmit, control, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: { income_date: new Date().toISOString().split('T')[0] },
  })

  const onSubmit = (data: FormData) => {
    createMutation.mutate(data as IncomeCreateRequest, { onSuccess: () => navigate('/income') })
  }

  return (
    <Box>
      <PageHeader title="Add Income" subtitle="Record a new income entry" />
      <Box component="form" onSubmit={handleSubmit(onSubmit)}>
        <Card>
          <CardHeader title="Income Details" />
          <Divider />
          <CardContent>
            <Grid container spacing={2}>
              <Grid item xs={12} sm={6}>
                <Controller
                  name="building_id"
                  control={control}
                  render={({ field }) => (
                    <FormControl fullWidth error={!!errors.building_id}>
                      <InputLabel>Building *</InputLabel>
                      <Select {...field} label="Building *">
                        {buildingsData?.items.map((b) => <MenuItem key={b.id} value={b.id}>{b.name}</MenuItem>)}
                      </Select>
                      <FormHelperText>{errors.building_id?.message}</FormHelperText>
                    </FormControl>
                  )}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <Controller
                  name="category"
                  control={control}
                  render={({ field }) => (
                    <FormControl fullWidth error={!!errors.category}>
                      <InputLabel>Category *</InputLabel>
                      <Select {...field} label="Category *">
                        {INCOME_CATEGORIES.map((c) => <MenuItem key={c.value} value={c.value}>{c.label}</MenuItem>)}
                      </Select>
                      <FormHelperText>{errors.category?.message}</FormHelperText>
                    </FormControl>
                  )}
                />
              </Grid>
              <Grid item xs={12}>
                <TextField fullWidth label="Title *" {...register('title')} error={!!errors.title} helperText={errors.title?.message} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Amount *" type="number" {...register('amount')} error={!!errors.amount} helperText={errors.amount?.message} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Income Date *" type="date" InputLabelProps={{ shrink: true }} {...register('income_date')} error={!!errors.income_date} helperText={errors.income_date?.message} />
              </Grid>
              <Grid item xs={12}>
                <TextField fullWidth label="Description" multiline rows={2} {...register('description')} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <FormControl fullWidth>
                  <InputLabel>Payment Method</InputLabel>
                  <Select defaultValue="" label="Payment Method" {...register('payment_method')}>
                    <MenuItem value="">None</MenuItem>
                    <MenuItem value="cash">Cash</MenuItem>
                    <MenuItem value="bank_transfer">Bank Transfer</MenuItem>
                    <MenuItem value="upi">UPI</MenuItem>
                    <MenuItem value="cheque">Cheque</MenuItem>
                    <MenuItem value="online">Online</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Reference Number" {...register('reference_number')} />
              </Grid>
              <Grid item xs={12}>
                <TextField fullWidth label="Notes" multiline rows={2} {...register('notes')} />
              </Grid>
            </Grid>
          </CardContent>
        </Card>
        <Box sx={{ display: 'flex', gap: 2, mt: 3, justifyContent: 'flex-end' }}>
          <Button variant="outlined" startIcon={<CancelIcon />} onClick={() => navigate('/income')} disabled={createMutation.isPending}>Cancel</Button>
          <Button type="submit" variant="contained" color="success" startIcon={createMutation.isPending ? <CircularProgress size={16} color="inherit" /> : <SaveIcon />} disabled={createMutation.isPending}>
            {createMutation.isPending ? 'Saving...' : 'Add Income'}
          </Button>
        </Box>
      </Box>
    </Box>
  )
}

export default IncomeFormPage
