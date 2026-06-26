import { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import {
  Avatar, Box, Button, Card, CardContent, CardHeader, Chip, CircularProgress,
  Divider, Grid, IconButton, Tab, Tabs, TextField, Typography,
} from '@mui/material'
import PhotoCamera from '@mui/icons-material/PhotoCamera'
import SaveIcon from '@mui/icons-material/Save'
import LockIcon from '@mui/icons-material/Lock'
import PersonIcon from '@mui/icons-material/Person'
import PageHeader from '@/components/common/PageHeader'
import { useMe, useUpdateProfile, useChangePassword, useUploadProfilePhoto } from '@/hooks/useAuth'
import { useAuthStore } from '@/store/authStore'
import { getInitials } from '@/utils/formatters'

const profileSchema = z.object({
  first_name: z.string().min(1, 'First name required'),
  last_name: z.string().min(1, 'Last name required'),
  phone: z.string().min(10, 'Valid phone required'),
})

const passwordSchema = z.object({
  current_password: z.string().min(6, 'Current password required'),
  new_password: z.string().min(8, 'Password must be at least 8 characters'),
  confirm_password: z.string(),
}).refine((d) => d.new_password === d.confirm_password, {
  message: 'Passwords do not match',
  path: ['confirm_password'],
})

type ProfileFormData = z.infer<typeof profileSchema>
type PasswordFormData = z.infer<typeof passwordSchema>

const ProfilePage = () => {
  const [searchParams] = useSearchParams()
  const defaultTab = searchParams.get('tab') === 'password' ? 1 : 0
  const [tab, setTab] = useState(defaultTab)
  const { user } = useAuthStore()
  const { data: profile } = useMe()
  const updateProfileMutation = useUpdateProfile()
  const changePasswordMutation = useChangePassword()
  const uploadPhotoMutation = useUploadProfilePhoto()

  const profileForm = useForm<ProfileFormData>({
    resolver: zodResolver(profileSchema),
  })

  const passwordForm = useForm<PasswordFormData>({
    resolver: zodResolver(passwordSchema),
  })

  useEffect(() => {
    if (profile) {
      profileForm.reset({
        first_name: profile.first_name,
        last_name: profile.last_name,
        phone: profile.phone,
      })
    }
  }, [profile, profileForm])

  const handlePhotoUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) uploadPhotoMutation.mutate(file)
  }

  const onProfileSubmit = (data: ProfileFormData) => {
    updateProfileMutation.mutate(data)
  }

  const onPasswordSubmit = (data: PasswordFormData) => {
    changePasswordMutation.mutate(data, {
      onSuccess: () => passwordForm.reset(),
    })
  }

  const currentUser = profile || user
  const fullName = currentUser ? `${currentUser.first_name} ${currentUser.last_name}` : ''

  return (
    <Box>
      <PageHeader title="My Profile" subtitle="View and manage your account" />

      <Grid container spacing={3}>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent sx={{ textAlign: 'center', py: 4 }}>
              <Box sx={{ position: 'relative', display: 'inline-block', mb: 2 }}>
                <Avatar
                  src={currentUser?.profile_photo || undefined}
                  sx={{ width: 100, height: 100, fontSize: 32, bgcolor: 'primary.main', mx: 'auto' }}
                >
                  {fullName ? getInitials(fullName) : <PersonIcon />}
                </Avatar>
                <input
                  accept="image/*"
                  style={{ display: 'none' }}
                  id="photo-upload"
                  type="file"
                  onChange={handlePhotoUpload}
                />
                <label htmlFor="photo-upload">
                  <IconButton
                    component="span"
                    size="small"
                    sx={{
                      position: 'absolute', bottom: 0, right: 0,
                      bgcolor: 'background.paper', border: '2px solid', borderColor: 'divider',
                    }}
                    disabled={uploadPhotoMutation.isPending}
                  >
                    {uploadPhotoMutation.isPending ? <CircularProgress size={14} /> : <PhotoCamera fontSize="small" />}
                  </IconButton>
                </label>
              </Box>
              <Typography variant="h6" fontWeight={700}>{fullName}</Typography>
              <Typography variant="body2" color="text.secondary" gutterBottom>{currentUser?.email}</Typography>
              <Chip
                label={currentUser?.role_name?.toUpperCase()}
                color="primary"
                size="small"
                sx={{ mt: 1 }}
              />
              {currentUser?.building_id && (
                <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 1 }}>
                  Building ID: {currentUser.building_id}
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={8}>
          <Card>
            <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ px: 2, pt: 1 }}>
              <Tab icon={<PersonIcon />} iconPosition="start" label="Profile Info" />
              <Tab icon={<LockIcon />} iconPosition="start" label="Change Password" />
            </Tabs>
            <Divider />

            {tab === 0 && (
              <Box component="form" onSubmit={profileForm.handleSubmit(onProfileSubmit)}>
                <CardContent>
                  <Grid container spacing={2}>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth label="First Name"
                        {...profileForm.register('first_name')}
                        error={!!profileForm.formState.errors.first_name}
                        helperText={profileForm.formState.errors.first_name?.message}
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth label="Last Name"
                        {...profileForm.register('last_name')}
                        error={!!profileForm.formState.errors.last_name}
                        helperText={profileForm.formState.errors.last_name?.message}
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth label="Email" type="email"
                        value={currentUser?.email || ''}
                        disabled
                        helperText="Email cannot be changed"
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth label="Phone"
                        {...profileForm.register('phone')}
                        error={!!profileForm.formState.errors.phone}
                        helperText={profileForm.formState.errors.phone?.message}
                      />
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth label="Role" value={currentUser?.role_name || ''} disabled
                        helperText="Role is assigned by admin"
                      />
                    </Grid>
                  </Grid>
                </CardContent>
                <Divider />
                <Box sx={{ p: 2, display: 'flex', justifyContent: 'flex-end' }}>
                  <Button
                    type="submit"
                    variant="contained"
                    startIcon={updateProfileMutation.isPending ? <CircularProgress size={16} color="inherit" /> : <SaveIcon />}
                    disabled={updateProfileMutation.isPending}
                  >
                    Save Changes
                  </Button>
                </Box>
              </Box>
            )}

            {tab === 1 && (
              <Box component="form" onSubmit={passwordForm.handleSubmit(onPasswordSubmit)}>
                <CardContent>
                  <Grid container spacing={2}>
                    <Grid item xs={12}>
                      <TextField
                        fullWidth label="Current Password" type="password"
                        {...passwordForm.register('current_password')}
                        error={!!passwordForm.formState.errors.current_password}
                        helperText={passwordForm.formState.errors.current_password?.message}
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <TextField
                        fullWidth label="New Password" type="password"
                        {...passwordForm.register('new_password')}
                        error={!!passwordForm.formState.errors.new_password}
                        helperText={passwordForm.formState.errors.new_password?.message || 'Minimum 8 characters'}
                      />
                    </Grid>
                    <Grid item xs={12}>
                      <TextField
                        fullWidth label="Confirm New Password" type="password"
                        {...passwordForm.register('confirm_password')}
                        error={!!passwordForm.formState.errors.confirm_password}
                        helperText={passwordForm.formState.errors.confirm_password?.message}
                      />
                    </Grid>
                  </Grid>
                </CardContent>
                <Divider />
                <Box sx={{ p: 2, display: 'flex', justifyContent: 'flex-end' }}>
                  <Button
                    type="submit"
                    variant="contained"
                    color="warning"
                    startIcon={changePasswordMutation.isPending ? <CircularProgress size={16} color="inherit" /> : <LockIcon />}
                    disabled={changePasswordMutation.isPending}
                  >
                    Change Password
                  </Button>
                </Box>
              </Box>
            )}
          </Card>
        </Grid>
      </Grid>
    </Box>
  )
}

export default ProfilePage
