import { useEffect } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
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
import { useExpense, useCreateExpense, useUpdateExpense } from '@/hooks/useExpenses'
import { useBuildings } from '@/hooks/useBuildings'
import { EXPENSE_CATEGORIES } from '@/utils/constants'
import type { ExpenseCreateRequest } from '@/types/expense.types'

const schema = z.object({
  building_id: z.string().min(1, 'Building required'),
  title: z.string().min(1, 'Title required'),
  description: z.string().optional(),
  category: z.string().min(1, 'Category required'),
  amount: z.coerce.number().positive('Amount must be positive'),
  expense_date: z.string().min(1, 'Date required'),
  vendor_name: z.string().optional(),
  vendor_phone: z.string().optional(),
  invoice_number: z.string().optional(),
  notes: z.string().optional(),
})

type FormData = z.infer<typeof schema>

const ExpenseFormPage = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const isEdit = !!id

  const { data: expense, isLoading: loadingExpense } = useExpense(id || '')
  const createMutation = useCreateExpense()
  const updateMutation = useUpdateExpense()
  const { data: buildingsData } = useBuildings({ page_size: 100 })

  const { register, handleSubmit, control, reset, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(schema),
  })

  useEffect(() => {
    if (expense && isEdit) {
      reset({
        building_id: expense.building_id,
        title: expense.title,
        description: expense.description || '',
        category: expense.category,
        amount: expense.amount,
        expense_date: expense.expense_date.split('T')[0],
        vendor_name: expense.vendor_name || '',
        vendor_phone: expense.vendor_phone || '',
        invoice_number: expense.invoice_number || '',
        notes: expense.notes || '',
      })
    }
  }, [expense, isEdit, reset])

  const onSubmit = (data: FormData) => {
    const payload = data as ExpenseCreateRequest
    if (isEdit && id) {
      updateMutation.mutate({ id, data: payload }, { onSuccess: () => navigate('/expenses') })
    } else {
      createMutation.mutate(payload, { onSuccess: () => navigate('/expenses') })
    }
  }

  const isLoading = createMutation.isPending || updateMutation.isPending

  if (loadingExpense && isEdit) {
    return <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>
  }

  return (
    <Box>
      <PageHeader title={isEdit ? 'Edit Expense' : 'Add Expense'} />
      <Box component="form" onSubmit={handleSubmit(onSubmit)}>
        <Card>
          <CardHeader title="Expense Details" />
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
                        {EXPENSE_CATEGORIES.map((c) => <MenuItem key={c.value} value={c.value}>{c.label}</MenuItem>)}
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
                <TextField fullWidth label="Expense Date *" type="date" InputLabelProps={{ shrink: true }} {...register('expense_date')} error={!!errors.expense_date} helperText={errors.expense_date?.message} />
              </Grid>
              <Grid item xs={12}>
                <TextField fullWidth label="Description" multiline rows={2} {...register('description')} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Vendor Name" {...register('vendor_name')} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Vendor Phone" {...register('vendor_phone')} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Invoice Number" {...register('invoice_number')} />
              </Grid>
              <Grid item xs={12}>
                <TextField fullWidth label="Notes" multiline rows={2} {...register('notes')} />
              </Grid>
            </Grid>
          </CardContent>
        </Card>
        <Box sx={{ display: 'flex', gap: 2, mt: 3, justifyContent: 'flex-end' }}>
          <Button variant="outlined" startIcon={<CancelIcon />} onClick={() => navigate('/expenses')} disabled={isLoading}>Cancel</Button>
          <Button type="submit" variant="contained" startIcon={isLoading ? <CircularProgress size={16} color="inherit" /> : <SaveIcon />} disabled={isLoading}>
            {isLoading ? 'Saving...' : isEdit ? 'Update' : 'Add Expense'}
          </Button>
        </Box>
      </Box>
    </Box>
  )
}

export default ExpenseFormPage
