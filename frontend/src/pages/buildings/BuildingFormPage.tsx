import { useEffect } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import {
  Box,
  Button,
  Card,
  CardContent,
  CardHeader,
  Divider,
  Grid,
  TextField,
  Typography,
  Chip,
  FormControl,
  FormHelperText,
  CircularProgress,
} from '@mui/material'
import SaveIcon from '@mui/icons-material/Save'
import CancelIcon from '@mui/icons-material/Cancel'
import PageHeader from '@/components/common/PageHeader'
import { useBuilding, useCreateBuilding, useUpdateBuilding } from '@/hooks/useBuildings'
import { AMENITIES } from '@/utils/constants'
import type { BuildingCreateRequest } from '@/types/building.types'

const schema = z.object({
  name: z.string().min(1, 'Building name is required'),
  address: z.string().min(1, 'Address is required'),
  city: z.string().min(1, 'City is required'),
  state: z.string().min(1, 'State is required'),
  pincode: z.string().regex(/^\d{6}$/, 'Pincode must be 6 digits'),
  total_floors: z.coerce.number().min(1, 'Must have at least 1 floor'),
  total_flats: z.coerce.number().min(1, 'Must have at least 1 flat'),
  registration_no: z.string().optional(),
  year_built: z.coerce.number().min(1800).max(new Date().getFullYear()).optional().or(z.literal('')),
  contact_email: z.string().email('Invalid email').optional().or(z.literal('')),
  contact_phone: z.string().optional(),
  amenities: z.array(z.string()).optional(),
})

type FormData = z.infer<typeof schema>

const BuildingFormPage = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const isEdit = !!id

  const { data: building, isLoading: loadingBuilding } = useBuilding(id || '')
  const createMutation = useCreateBuilding()
  const updateMutation = useUpdateBuilding()

  const {
    register,
    handleSubmit,
    control,
    reset,
    watch,
    setValue,
    formState: { errors },
  } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: { amenities: [] },
  })

  useEffect(() => {
    if (building && isEdit) {
      reset({
        name: building.name,
        address: building.address,
        city: building.city,
        state: building.state,
        pincode: building.pincode,
        total_floors: building.total_floors,
        total_flats: building.total_flats,
        registration_no: building.registration_no || '',
        year_built: building.year_built || '',
        contact_email: building.contact_email || '',
        contact_phone: building.contact_phone || '',
        amenities: building.amenities || [],
      })
    }
  }, [building, isEdit, reset])

  const selectedAmenities = watch('amenities') || []

  const toggleAmenity = (amenity: string) => {
    const current = selectedAmenities
    if (current.includes(amenity)) {
      setValue('amenities', current.filter((a) => a !== amenity))
    } else {
      setValue('amenities', [...current, amenity])
    }
  }

  const onSubmit = (data: FormData) => {
    const payload: BuildingCreateRequest = {
      ...data,
      year_built: data.year_built ? Number(data.year_built) : undefined,
      contact_email: data.contact_email || undefined,
      contact_phone: data.contact_phone || undefined,
      registration_no: data.registration_no || undefined,
    }

    if (isEdit && id) {
      updateMutation.mutate(
        { id, data: payload },
        { onSuccess: () => navigate('/buildings') },
      )
    } else {
      createMutation.mutate(payload, {
        onSuccess: () => navigate('/buildings'),
      })
    }
  }

  const isLoading = createMutation.isPending || updateMutation.isPending

  if (loadingBuilding && isEdit) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
        <CircularProgress />
      </Box>
    )
  }

  return (
    <Box>
      <PageHeader
        title={isEdit ? 'Edit Building' : 'Add Building'}
        subtitle={isEdit ? `Editing: ${building?.name}` : 'Register a new building'}
      />

      <Box component="form" onSubmit={handleSubmit(onSubmit)}>
        <Grid container spacing={3}>
          <Grid item xs={12} md={8}>
            <Card>
              <CardHeader title="Basic Information" />
              <Divider />
              <CardContent>
                <Grid container spacing={2}>
                  <Grid item xs={12}>
                    <TextField
                      fullWidth
                      label="Building Name *"
                      {...register('name')}
                      error={!!errors.name}
                      helperText={errors.name?.message}
                    />
                  </Grid>
                  <Grid item xs={12}>
                    <TextField
                      fullWidth
                      label="Address *"
                      multiline
                      rows={2}
                      {...register('address')}
                      error={!!errors.address}
                      helperText={errors.address?.message}
                    />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      label="City *"
                      {...register('city')}
                      error={!!errors.city}
                      helperText={errors.city?.message}
                    />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      label="State *"
                      {...register('state')}
                      error={!!errors.state}
                      helperText={errors.state?.message}
                    />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      label="Pincode *"
                      {...register('pincode')}
                      error={!!errors.pincode}
                      helperText={errors.pincode?.message}
                    />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      label="Registration Number"
                      {...register('registration_no')}
                      error={!!errors.registration_no}
                      helperText={errors.registration_no?.message}
                    />
                  </Grid>
                  <Grid item xs={12} sm={4}>
                    <TextField
                      fullWidth
                      label="Total Floors *"
                      type="number"
                      {...register('total_floors')}
                      error={!!errors.total_floors}
                      helperText={errors.total_floors?.message}
                    />
                  </Grid>
                  <Grid item xs={12} sm={4}>
                    <TextField
                      fullWidth
                      label="Total Flats *"
                      type="number"
                      {...register('total_flats')}
                      error={!!errors.total_flats}
                      helperText={errors.total_flats?.message}
                    />
                  </Grid>
                  <Grid item xs={12} sm={4}>
                    <TextField
                      fullWidth
                      label="Year Built"
                      type="number"
                      {...register('year_built')}
                      error={!!errors.year_built}
                      helperText={errors.year_built?.message}
                    />
                  </Grid>
                </Grid>
              </CardContent>
            </Card>

            <Card sx={{ mt: 3 }}>
              <CardHeader title="Contact Information" />
              <Divider />
              <CardContent>
                <Grid container spacing={2}>
                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      label="Contact Email"
                      type="email"
                      {...register('contact_email')}
                      error={!!errors.contact_email}
                      helperText={errors.contact_email?.message}
                    />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <TextField
                      fullWidth
                      label="Contact Phone"
                      {...register('contact_phone')}
                      error={!!errors.contact_phone}
                      helperText={errors.contact_phone?.message}
                    />
                  </Grid>
                </Grid>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={4}>
            <Card>
              <CardHeader title="Amenities" subheader="Select available amenities" />
              <Divider />
              <CardContent>
                <Controller
                  name="amenities"
                  control={control}
                  render={() => (
                    <FormControl fullWidth>
                      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                        {AMENITIES.map((amenity) => (
                          <Chip
                            key={amenity}
                            label={amenity}
                            clickable
                            color={selectedAmenities.includes(amenity) ? 'primary' : 'default'}
                            variant={selectedAmenities.includes(amenity) ? 'filled' : 'outlined'}
                            onClick={() => toggleAmenity(amenity)}
                          />
                        ))}
                      </Box>
                      {errors.amenities && (
                        <FormHelperText error>{errors.amenities.message}</FormHelperText>
                      )}
                    </FormControl>
                  )}
                />
                <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
                  {selectedAmenities.length} amenities selected
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        <Box sx={{ display: 'flex', gap: 2, mt: 3, justifyContent: 'flex-end' }}>
          <Button
            variant="outlined"
            startIcon={<CancelIcon />}
            onClick={() => navigate('/buildings')}
            disabled={isLoading}
          >
            Cancel
          </Button>
          <Button
            type="submit"
            variant="contained"
            startIcon={isLoading ? <CircularProgress size={16} color="inherit" /> : <SaveIcon />}
            disabled={isLoading}
          >
            {isLoading ? 'Saving...' : isEdit ? 'Update Building' : 'Create Building'}
          </Button>
        </Box>
      </Box>
    </Box>
  )
}

export default BuildingFormPage
