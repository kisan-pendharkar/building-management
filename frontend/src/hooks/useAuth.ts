import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import {
  loginApi,
  logoutApi,
  getMeApi,
  forgotPasswordApi,
  changePasswordApi,
  updateProfileApi,
  uploadProfilePhotoApi,
} from '@/api/authApi'
import { useAuthStore } from '@/store/authStore'
import type { LoginRequest, ForgotPasswordRequest, ChangePasswordRequest, UserProfile } from '@/types/auth.types'

export const useLogin = () => {
  const { setToken, setUser } = useAuthStore()
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (data: LoginRequest) => loginApi(data),
    onSuccess: async (tokenResponse) => {
      setToken(tokenResponse.access_token, tokenResponse.refresh_token)
      try {
        const user = await getMeApi()
        setUser(user)
        queryClient.setQueryData(['me'], user)
        toast.success('Welcome back!')
        navigate('/dashboard')
      } catch {
        toast.error('Failed to fetch user profile')
      }
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Invalid credentials')
    },
  })
}

export const useLogout = () => {
  const { logout } = useAuthStore()
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: logoutApi,
    onSettled: () => {
      logout()
      queryClient.clear()
      navigate('/login')
      toast.success('Logged out successfully')
    },
  })
}

export const useMe = () => {
  const { isAuthenticated } = useAuthStore()

  return useQuery({
    queryKey: ['me'],
    queryFn: getMeApi,
    enabled: isAuthenticated,
    staleTime: 10 * 60 * 1000,
  })
}

export const useForgotPassword = () => {
  return useMutation({
    mutationFn: (data: ForgotPasswordRequest) => forgotPasswordApi(data),
    onSuccess: () => {
      toast.success('Password reset link sent to your email')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to send reset link')
    },
  })
}

export const useChangePassword = () => {
  return useMutation({
    mutationFn: (data: ChangePasswordRequest) => changePasswordApi(data),
    onSuccess: () => {
      toast.success('Password changed successfully')
    },
    onError: (error: { response?: { data?: { detail?: string } } }) => {
      toast.error(error?.response?.data?.detail || 'Failed to change password')
    },
  })
}

export const useUpdateProfile = () => {
  const { updateUser } = useAuthStore()
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (data: Partial<UserProfile>) => updateProfileApi(data),
    onSuccess: (user) => {
      updateUser(user)
      queryClient.setQueryData(['me'], user)
      toast.success('Profile updated successfully')
    },
    onError: () => {
      toast.error('Failed to update profile')
    },
  })
}

export const useUploadProfilePhoto = () => {
  const { updateUser } = useAuthStore()
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (file: File) => uploadProfilePhotoApi(file),
    onSuccess: (user) => {
      updateUser(user)
      queryClient.setQueryData(['me'], user)
      toast.success('Profile photo updated')
    },
    onError: () => {
      toast.error('Failed to upload photo')
    },
  })
}
