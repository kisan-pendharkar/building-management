import { useState } from 'react'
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
import { useCreateComplaint } from '@/hooks/useComplaints'
import { useBuildings } from '@/hooks/useBuildings'
import { useAllFlats } from '@/hooks/useFlats'
import { COMPLAINT_CATEGORIES, COMPLAINT_PRIORITIES } from '@/utils/constants'
import type { ComplaintCreateRequest } from '@/types/complaint.types'

const schema = z.object({
  building_id: z.string().min(1, 'Building required'),
  flat_id: z.string().min(1, 'Flat required'),
  title: z.string().min(1, 'Title required'),
  description: z.string().min(10, 'Description must be at least 10 characters'),
  category: z.string().min(1, 'Category required'),
  priority: z.string().min(1, 'Priority required'),
})

type FormData = z.infer<typeof schema>

const ComplaintFormPage = () => {
  const navigate = useNavigate()
  const [selectedBuilding, setSelectedBuilding] = useState('')
  const createMutation = useCreateComplaint()
  const { data: buildingsData } = useBuildings({ page_size: 100 })
  const { data: flatsData } = useAllFlats({ building_id: selectedBuilding, page_size: 200 })

  const { register, handleSubmit, control, watch, setValue, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: { priority: 'medium' },
  })

  const watchBuilding = watch('building_id')
  if (watchBuilding && watchBuilding !== selectedBuilding) {
    setSelectedBuilding(watchBuilding)
    setValue('flat_id', '')
  }

  const onSubmit = (data: FormData) => {
    createMutation.mutate(data as ComplaintCreateRequest, { onSuccess: () => navigate('/complaints') })
  }

  return (
    <Box>
      <PageHeader title="Raise Complaint" subtitle="Submit a new complaint" />
      <Box component="form" onSubmit={handleSubmit(onSubmit)}>
        <Card>
          <CardHeader title="Complaint Details" />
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
                  name="flat_id"
                  control={control}
                  render={({ field }) => (
                    <FormControl fullWidth error={!!errors.flat_id} disabled={!selectedBuilding}>
                      <InputLabel>Flat *</InputLabel>
                      <Select {...field} label="Flat *">
                        {flatsData?.items.map((f) => <MenuItem key={f.id} value={f.id}>{f.flat_number}</MenuItem>)}
                      </Select>
                      <FormHelperText>{errors.flat_id?.message}</FormHelperText>
                    </FormControl>
                  )}
                />
              </Grid>
              <Grid item xs={12}>
                <TextField fullWidth label="Title *" {...register('title')} error={!!errors.title} helperText={errors.title?.message} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <Controller
                  name="category"
                  control={control}
                  render={({ field }) => (
                    <FormControl fullWidth error={!!errors.category}>
                      <InputLabel>Category *</InputLabel>
                      <Select {...field} label="Category *">
                        {COMPLAINT_CATEGORIES.map((c) => <MenuItem key={c.value} value={c.value}>{c.label}</MenuItem>)}
                      </Select>
                      <FormHelperText>{errors.category?.message}</FormHelperText>
                    </FormControl>
                  )}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <Controller
                  name="priority"
                  control={control}
                  render={({ field }) => (
                    <FormControl fullWidth error={!!errors.priority}>
                      <InputLabel>Priority *</InputLabel>
                      <Select {...field} label="Priority *">
                        {COMPLAINT_PRIORITIES.map((p) => <MenuItem key={p.value} value={p.value}>{p.label}</MenuItem>)}
                      </Select>
                      <FormHelperText>{errors.priority?.message}</FormHelperText>
                    </FormControl>
                  )}
                />
              </Grid>
              <Grid item xs={12}>
                <TextField fullWidth label="Description *" multiline rows={4} {...register('description')} error={!!errors.description} helperText={errors.description?.message} placeholder="Describe the issue in detail..." />
              </Grid>
            </Grid>
          </CardContent>
        </Card>
        <Box sx={{ display: 'flex', gap: 2, mt: 3, justifyContent: 'flex-end' }}>
          <Button variant="outlined" startIcon={<CancelIcon />} onClick={() => navigate('/complaints')} disabled={createMutation.isPending}>Cancel</Button>
          <Button type="submit" variant="contained" startIcon={createMutation.isPending ? <CircularProgress size={16} color="inherit" /> : <SaveIcon />} disabled={createMutation.isPending}>
            {createMutation.isPending ? 'Submitting...' : 'Submit Complaint'}
          </Button>
        </Box>
      </Box>
    </Box>
  )
}

export default ComplaintFormPage
