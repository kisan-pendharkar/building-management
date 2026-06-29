import { useEffect } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import {
  Box, Button, Card, CardContent, CardHeader, CircularProgress, Divider,
  FormControl, FormControlLabel, FormHelperText, Grid, InputLabel, MenuItem,
  Select, Switch, TextField,
} from '@mui/material'
import SaveIcon from '@mui/icons-material/Save'
import CancelIcon from '@mui/icons-material/Cancel'
import PageHeader from '@/components/common/PageHeader'
import { useNotice, useCreateNotice, useUpdateNotice } from '@/hooks/useNotices'
import { useBuildings } from '@/hooks/useBuildings'
import { NOTICE_CATEGORIES } from '@/utils/constants'
import type { NoticeCreateRequest } from '@/types/notice.types'

const schema = z.object({
  building_id: z.string().min(1, 'Building required'),
  title: z.string().min(1, 'Title required'),
  content: z.string().min(1, 'Content required'),
  category: z.string().min(1, 'Category required'),
  publish_date: z.string().optional(),
  expiry_date: z.string().optional(),
  is_pinned: z.boolean().optional(),
})

type FormData = z.infer<typeof schema>

const NoticeFormPage = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const isEdit = !!id

  const { data: notice, isLoading: loadingNotice } = useNotice(id || '')
  const createMutation = useCreateNotice()
  const updateMutation = useUpdateNotice()
  const { data: buildingsData } = useBuildings({ page_size: 100 })

  const { register, handleSubmit, control, reset, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: { is_pinned: false },
  })

  useEffect(() => {
    if (notice && isEdit) {
      reset({
        building_id: notice.building_id,
        title: notice.title,
        content: notice.content,
        category: notice.category,
        publish_date: notice.publish_date?.split('T')[0] || '',
        expiry_date: notice.expiry_date?.split('T')[0] || '',
        is_pinned: notice.is_pinned,
      })
    }
  }, [notice, isEdit, reset])

  const onSubmit = (data: FormData) => {
    const payload = data as NoticeCreateRequest
    if (isEdit && id) {
      updateMutation.mutate({ id, data: payload }, { onSuccess: () => navigate('/notices') })
    } else {
      createMutation.mutate(payload, { onSuccess: () => navigate('/notices') })
    }
  }

  const isLoading = createMutation.isPending || updateMutation.isPending

  if (loadingNotice && isEdit) {
    return <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>
  }

  return (
    <Box>
      <PageHeader title={isEdit ? 'Edit Notice' : 'Create Notice'} />
      <Box component="form" onSubmit={handleSubmit(onSubmit)}>
        <Card>
          <CardHeader title="Notice Details" />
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
                        {NOTICE_CATEGORIES.map((c) => <MenuItem key={c.value} value={c.value}>{c.label}</MenuItem>)}
                      </Select>
                      <FormHelperText>{errors.category?.message}</FormHelperText>
                    </FormControl>
                  )}
                />
              </Grid>
              <Grid item xs={12}>
                <TextField fullWidth label="Title *" {...register('title')} error={!!errors.title} helperText={errors.title?.message} />
              </Grid>
              <Grid item xs={12}>
                <TextField fullWidth label="Content *" multiline rows={6} {...register('content')} error={!!errors.content} helperText={errors.content?.message} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Publish Date" type="date" InputLabelProps={{ shrink: true }} {...register('publish_date')} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Expiry Date" type="date" InputLabelProps={{ shrink: true }} {...register('expiry_date')} />
              </Grid>
              <Grid item xs={12}>
                <Controller
                  name="is_pinned"
                  control={control}
                  render={({ field }) => (
                    <FormControlLabel
                      control={<Switch {...field} checked={field.value} />}
                      label="Pin this notice (always show at top)"
                    />
                  )}
                />
              </Grid>
            </Grid>
          </CardContent>
        </Card>
        <Box sx={{ display: 'flex', gap: 2, mt: 3, justifyContent: 'flex-end' }}>
          <Button variant="outlined" startIcon={<CancelIcon />} onClick={() => navigate('/notices')} disabled={isLoading}>Cancel</Button>
          <Button type="submit" variant="contained" startIcon={isLoading ? <CircularProgress size={16} color="inherit" /> : <SaveIcon />} disabled={isLoading}>
            {isLoading ? 'Saving...' : isEdit ? 'Update Notice' : 'Create Notice'}
          </Button>
        </Box>
      </Box>
    </Box>
  )
}

export default NoticeFormPage
