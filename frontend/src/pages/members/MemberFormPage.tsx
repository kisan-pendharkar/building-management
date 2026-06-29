import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useForm, Controller, useFieldArray } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import {
  Box, Button, Card, CardContent, CardHeader, Divider, Grid, TextField,
  Typography, FormControl, InputLabel, Select, MenuItem, FormHelperText,
  CircularProgress, IconButton, Avatar,
} from '@mui/material'
import SaveIcon from '@mui/icons-material/Save'
import CancelIcon from '@mui/icons-material/Cancel'
import AddIcon from '@mui/icons-material/Add'
import DeleteIcon from '@mui/icons-material/Delete'
import PhotoCamera from '@mui/icons-material/PhotoCamera'
import PageHeader from '@/components/common/PageHeader'
import { useMember, useCreateMember, useUpdateMember } from '@/hooks/useMembers'
import { useBuildings } from '@/hooks/useBuildings'
import { useFlats } from '@/hooks/useFlats'
import { ID_PROOF_TYPES, MEMBER_TYPES } from '@/utils/constants'

const schema = z.object({
  first_name: z.string().min(1, 'First name required'),
  last_name: z.string().min(1, 'Last name required'),
  email: z.string().email('Valid email required'),
  phone: z.string().min(10, 'Valid phone required'),
  alternate_phone: z.string().optional(),
  building_id: z.string().min(1, 'Building required'),
  flat_id: z.string().min(1, 'Flat required'),
  member_type: z.enum(['owner', 'tenant']),
  move_in_date: z.string().min(1, 'Move-in date required'),
  id_proof_type: z.string().optional(),
  id_proof_number: z.string().optional(),
  emergency_contact_name: z.string().optional(),
  emergency_contact_phone: z.string().optional(),
  vehicles: z.array(z.object({ vehicle_number: z.string(), vehicle_type: z.string() })).optional(),
})

type FormData = z.infer<typeof schema>

const MemberFormPage = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const isEdit = !!id
  const [selectedBuilding, setSelectedBuilding] = useState('')

  const { data: member, isLoading: loadingMember } = useMember(id || '')
  const createMutation = useCreateMember()
  const updateMutation = useUpdateMember()
  const { data: buildingsData } = useBuildings({ page_size: 100 })
  const { data: flatsData } = useFlats(selectedBuilding, { page_size: 200, status: 'vacant' })

  const {
    register, handleSubmit, control, reset, watch, setValue,
    formState: { errors },
  } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: { member_type: 'owner', vehicles: [] },
  })

  const { fields: vehicleFields, append: appendVehicle, remove: removeVehicle } = useFieldArray({
    control,
    name: 'vehicles',
  })

  const watchBuilding = watch('building_id')

  useEffect(() => {
    if (watchBuilding) setSelectedBuilding(watchBuilding)
  }, [watchBuilding])

  useEffect(() => {
    if (member && isEdit) {
      setSelectedBuilding(member.building_id)
      reset({
        first_name: member.first_name,
        last_name: member.last_name,
        email: member.email,
        phone: member.phone,
        alternate_phone: member.alternate_phone || '',
        building_id: member.building_id,
        flat_id: member.flat_id,
        member_type: member.member_type,
        move_in_date: member.move_in_date.split('T')[0],
        id_proof_type: member.id_proof_type || '',
        id_proof_number: member.id_proof_number || '',
        emergency_contact_name: member.emergency_contact?.name || '',
        emergency_contact_phone: member.emergency_contact?.phone || '',
        vehicles: member.vehicles || [],
      })
    }
  }, [member, isEdit, reset])

  const onSubmit = (data: FormData) => {
    const payload = {
      building_id: data.building_id,
      flat_id: data.flat_id,
      first_name: data.first_name,
      last_name: data.last_name,
      email: data.email,
      phone: data.phone,
      alternate_phone: data.alternate_phone || undefined,
      member_type: data.member_type,
      move_in_date: data.move_in_date,
      id_proof_type: data.id_proof_type || undefined,
      id_proof_number: data.id_proof_number || undefined,
      emergency_contact:
        data.emergency_contact_name
          ? { name: data.emergency_contact_name, phone: data.emergency_contact_phone || '' }
          : undefined,
      vehicles: data.vehicles || [],
    }

    if (isEdit && id) {
      updateMutation.mutate({ id, data: payload }, { onSuccess: () => navigate('/members') })
    } else {
      createMutation.mutate(payload, { onSuccess: () => navigate('/members') })
    }
  }

  const isLoading = createMutation.isPending || updateMutation.isPending

  if (loadingMember && isEdit) {
    return <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>
  }

  return (
    <Box>
      <PageHeader
        title={isEdit ? 'Edit Member' : 'Add Member'}
        subtitle={isEdit ? 'Update member information' : 'Register a new resident'}
      />

      <Box component="form" onSubmit={handleSubmit(onSubmit)}>
        <Grid container spacing={3}>
          <Grid item xs={12} md={8}>
            {/* Section 1: Personal Info */}
            <Card sx={{ mb: 3 }}>
              <CardHeader title="Personal Information" />
              <Divider />
              <CardContent>
                <Grid container spacing={2}>
                  <Grid item xs={12} sx={{ display: 'flex', justifyContent: 'center', mb: 1 }}>
                    <Box sx={{ position: 'relative' }}>
                      <Avatar sx={{ width: 80, height: 80, bgcolor: 'primary.main', fontSize: 24 }}>
                        {watch('first_name')?.[0]?.toUpperCase() || 'M'}
                      </Avatar>
                      <IconButton
                        size="small"
                        sx={{
                          position: 'absolute', bottom: 0, right: 0,
                          bgcolor: 'background.paper', border: '1px solid', borderColor: 'divider',
                        }}
                      >
                        <PhotoCamera fontSize="small" />
                      </IconButton>
                    </Box>
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <TextField fullWidth label="First Name *" {...register('first_name')} error={!!errors.first_name} helperText={errors.first_name?.message} />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <TextField fullWidth label="Last Name *" {...register('last_name')} error={!!errors.last_name} helperText={errors.last_name?.message} />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <TextField fullWidth label="Email *" type="email" {...register('email')} error={!!errors.email} helperText={errors.email?.message} />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <TextField fullWidth label="Phone *" {...register('phone')} error={!!errors.phone} helperText={errors.phone?.message} />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <TextField fullWidth label="Alternate Phone" {...register('alternate_phone')} />
                  </Grid>
                </Grid>
              </CardContent>
            </Card>

            {/* Section 2: Flat Assignment */}
            <Card sx={{ mb: 3 }}>
              <CardHeader title="Flat Assignment" />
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
                            {buildingsData?.items.map((b) => (
                              <MenuItem key={b.id} value={b.id}>{b.name}</MenuItem>
                            ))}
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
                            {flatsData?.items.map((f) => (
                              <MenuItem key={f.id} value={f.id}>
                                {f.flat_number} ({f.flat_type})
                              </MenuItem>
                            ))}
                          </Select>
                          <FormHelperText>{errors.flat_id?.message}</FormHelperText>
                        </FormControl>
                      )}
                    />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <Controller
                      name="member_type"
                      control={control}
                      render={({ field }) => (
                        <FormControl fullWidth>
                          <InputLabel>Member Type *</InputLabel>
                          <Select {...field} label="Member Type *">
                            {MEMBER_TYPES.map((t) => (
                              <MenuItem key={t.value} value={t.value}>{t.label}</MenuItem>
                            ))}
                          </Select>
                        </FormControl>
                      )}
                    />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      label="Move In Date *"
                      type="date"
                      InputLabelProps={{ shrink: true }}
                      {...register('move_in_date')}
                      error={!!errors.move_in_date}
                      helperText={errors.move_in_date?.message}
                    />
                  </Grid>
                </Grid>
              </CardContent>
            </Card>

            {/* Section 3: ID Proof */}
            <Card sx={{ mb: 3 }}>
              <CardHeader title="Identity Proof" />
              <Divider />
              <CardContent>
                <Grid container spacing={2}>
                  <Grid item xs={12} sm={6}>
                    <Controller
                      name="id_proof_type"
                      control={control}
                      render={({ field }) => (
                        <FormControl fullWidth>
                          <InputLabel>ID Proof Type</InputLabel>
                          <Select {...field} label="ID Proof Type">
                            <MenuItem value="">None</MenuItem>
                            {ID_PROOF_TYPES.map((t) => (
                              <MenuItem key={t.value} value={t.value}>{t.label}</MenuItem>
                            ))}
                          </Select>
                        </FormControl>
                      )}
                    />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <TextField fullWidth label="ID Proof Number" {...register('id_proof_number')} />
                  </Grid>
                </Grid>
              </CardContent>
            </Card>

            {/* Section 4: Emergency Contact */}
            <Card sx={{ mb: 3 }}>
              <CardHeader title="Emergency Contact" />
              <Divider />
              <CardContent>
                <Grid container spacing={2}>
                  <Grid item xs={12} sm={6}>
                    <TextField fullWidth label="Contact Name" {...register('emergency_contact_name')} />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <TextField fullWidth label="Contact Phone" {...register('emergency_contact_phone')} />
                  </Grid>
                </Grid>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={4}>
            {/* Section 5: Vehicles */}
            <Card>
              <CardHeader
                title="Vehicle Details"
                action={
                  <IconButton
                    size="small"
                    onClick={() => appendVehicle({ vehicle_number: '', vehicle_type: 'car' })}
                  >
                    <AddIcon />
                  </IconButton>
                }
              />
              <Divider />
              <CardContent>
                {vehicleFields.length === 0 ? (
                  <Typography variant="body2" color="text.secondary" align="center" sx={{ py: 2 }}>
                    No vehicles added. Click + to add.
                  </Typography>
                ) : (
                  vehicleFields.map((field, index) => (
                    <Box key={field.id} sx={{ display: 'flex', gap: 1, mb: 1.5, alignItems: 'flex-start' }}>
                      <TextField
                        size="small"
                        label="Vehicle No"
                        {...register(`vehicles.${index}.vehicle_number`)}
                        sx={{ flex: 1 }}
                      />
                      <Controller
                        name={`vehicles.${index}.vehicle_type`}
                        control={control}
                        render={({ field: f }) => (
                          <FormControl size="small" sx={{ width: 110 }}>
                            <InputLabel>Type</InputLabel>
                            <Select {...f} label="Type">
                              <MenuItem value="car">Car</MenuItem>
                              <MenuItem value="bike">Bike</MenuItem>
                              <MenuItem value="scooter">Scooter</MenuItem>
                              <MenuItem value="other">Other</MenuItem>
                            </Select>
                          </FormControl>
                        )}
                      />
                      <IconButton size="small" color="error" onClick={() => removeVehicle(index)}>
                        <DeleteIcon fontSize="small" />
                      </IconButton>
                    </Box>
                  ))
                )}
                <Button
                  size="small"
                  startIcon={<AddIcon />}
                  onClick={() => appendVehicle({ vehicle_number: '', vehicle_type: 'car' })}
                  sx={{ mt: 1 }}
                >
                  Add Vehicle
                </Button>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        <Box sx={{ display: 'flex', gap: 2, mt: 3, justifyContent: 'flex-end' }}>
          <Button variant="outlined" startIcon={<CancelIcon />} onClick={() => navigate('/members')} disabled={isLoading}>
            Cancel
          </Button>
          <Button type="submit" variant="contained" startIcon={isLoading ? <CircularProgress size={16} color="inherit" /> : <SaveIcon />} disabled={isLoading}>
            {isLoading ? 'Saving...' : isEdit ? 'Update Member' : 'Add Member'}
          </Button>
        </Box>
      </Box>
    </Box>
  )
}

export default MemberFormPage
