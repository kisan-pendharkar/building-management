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
import { useStaffMember, useCreateStaff, useUpdateStaff } from '@/hooks/useStaff'
import { useBuildings } from '@/hooks/useBuildings'
import { STAFF_ROLES, ID_PROOF_TYPES } from '@/utils/constants'
import type { StaffCreateRequest } from '@/types/staff.types'

const schema = z.object({
  building_id: z.string().min(1, 'Building required'),
  first_name: z.string().min(1, 'First name required'),
  last_name: z.string().min(1, 'Last name required'),
  phone: z.string().min(10, 'Valid phone required'),
  email: z.string().email('Valid email required').optional().or(z.literal('')),
  role: z.string().min(1, 'Role required'),
  department: z.string().optional(),
  salary: z.coerce.number().optional().or(z.literal('')),
  join_date: z.string().min(1, 'Join date required'),
  id_proof_type: z.string().optional(),
  id_proof_number: z.string().optional(),
  address: z.string().optional(),
})

type FormData = z.infer<typeof schema>

const StaffFormPage = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const isEdit = !!id

  const { data: staff, isLoading: loadingStaff } = useStaffMember(id || '')
  const createMutation = useCreateStaff()
  const updateMutation = useUpdateStaff()
  const { data: buildingsData } = useBuildings({ page_size: 100 })

  const { register, handleSubmit, control, reset, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: { join_date: new Date().toISOString().split('T')[0] },
  })

  useEffect(() => {
    if (staff && isEdit) {
      reset({
        building_id: staff.building_id,
        first_name: staff.first_name,
        last_name: staff.last_name,
        phone: staff.phone,
        email: staff.email || '',
        role: staff.role,
        department: staff.department || '',
        salary: staff.salary || '',
        join_date: staff.join_date.split('T')[0],
        id_proof_type: staff.id_proof_type || '',
        id_proof_number: staff.id_proof_number || '',
        address: staff.address || '',
      })
    }
  }, [staff, isEdit, reset])

  const onSubmit = (data: FormData) => {
    const payload: StaffCreateRequest = {
      building_id: data.building_id,
      first_name: data.first_name,
      last_name: data.last_name,
      phone: data.phone,
      email: data.email || undefined,
      role: data.role as StaffCreateRequest['role'],
      department: data.department || undefined,
      salary: data.salary ? Number(data.salary) : undefined,
      join_date: data.join_date,
      id_proof_type: data.id_proof_type || undefined,
      id_proof_number: data.id_proof_number || undefined,
      address: data.address || undefined,
    }
    if (isEdit && id) {
      updateMutation.mutate({ id, data: payload }, { onSuccess: () => navigate('/staff') })
    } else {
      createMutation.mutate(payload, { onSuccess: () => navigate('/staff') })
    }
  }

  const isLoading = createMutation.isPending || updateMutation.isPending

  if (loadingStaff && isEdit) {
    return <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>
  }

  return (
    <Box>
      <PageHeader title={isEdit ? 'Edit Staff Member' : 'Add Staff Member'} />
      <Box component="form" onSubmit={handleSubmit(onSubmit)}>
        <Card>
          <CardHeader title="Staff Information" />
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
                  name="role"
                  control={control}
                  render={({ field }) => (
                    <FormControl fullWidth error={!!errors.role}>
                      <InputLabel>Role *</InputLabel>
                      <Select {...field} label="Role *">
                        {STAFF_ROLES.map((r) => <MenuItem key={r.value} value={r.value}>{r.label}</MenuItem>)}
                      </Select>
                      <FormHelperText>{errors.role?.message}</FormHelperText>
                    </FormControl>
                  )}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="First Name *" {...register('first_name')} error={!!errors.first_name} helperText={errors.first_name?.message} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Last Name *" {...register('last_name')} error={!!errors.last_name} helperText={errors.last_name?.message} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Phone *" {...register('phone')} error={!!errors.phone} helperText={errors.phone?.message} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Email" type="email" {...register('email')} error={!!errors.email} helperText={errors.email?.message} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Department" {...register('department')} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Salary" type="number" {...register('salary')} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="Join Date *" type="date" InputLabelProps={{ shrink: true }} {...register('join_date')} error={!!errors.join_date} helperText={errors.join_date?.message} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <Controller
                  name="id_proof_type"
                  control={control}
                  render={({ field }) => (
                    <FormControl fullWidth>
                      <InputLabel>ID Proof Type</InputLabel>
                      <Select {...field} label="ID Proof Type">
                        <MenuItem value="">None</MenuItem>
                        {ID_PROOF_TYPES.map((t) => <MenuItem key={t.value} value={t.value}>{t.label}</MenuItem>)}
                      </Select>
                    </FormControl>
                  )}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField fullWidth label="ID Proof Number" {...register('id_proof_number')} />
              </Grid>
              <Grid item xs={12}>
                <TextField fullWidth label="Address" multiline rows={2} {...register('address')} />
              </Grid>
            </Grid>
          </CardContent>
        </Card>
        <Box sx={{ display: 'flex', gap: 2, mt: 3, justifyContent: 'flex-end' }}>
          <Button variant="outlined" startIcon={<CancelIcon />} onClick={() => navigate('/staff')} disabled={isLoading}>Cancel</Button>
          <Button type="submit" variant="contained" startIcon={isLoading ? <CircularProgress size={16} color="inherit" /> : <SaveIcon />} disabled={isLoading}>
            {isLoading ? 'Saving...' : isEdit ? 'Update Staff' : 'Add Staff'}
          </Button>
        </Box>
      </Box>
    </Box>
  )
}

export default StaffFormPage
