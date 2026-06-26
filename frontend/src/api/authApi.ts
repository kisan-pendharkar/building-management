import { apiClient } from './axiosInstance'
import {
  LoginRequest,
  TokenResponse,
  UserProfile,
  ForgotPasswordRequest,
  ResetPasswordRequest,
  ChangePasswordRequest,
  RefreshTokenRequest,
} from '@/types/auth.types'

export const loginApi = (data: LoginRequest): Promise<TokenResponse> =>
  apiClient.post('/auth/login', data).then((r) => r.data)

export const logoutApi = (): Promise<void> =>
  apiClient.post('/auth/logout').then((r) => r.data)

export const refreshTokenApi = (data: RefreshTokenRequest): Promise<TokenResponse> =>
  apiClient.post('/auth/refresh', data).then((r) => r.data)

export const getMeApi = (): Promise<UserProfile> =>
  apiClient.get('/auth/me').then((r) => r.data)

export const forgotPasswordApi = (data: ForgotPasswordRequest): Promise<{ message: string }> =>
  apiClient.post('/auth/forgot-password', data).then((r) => r.data)

export const resetPasswordApi = (data: ResetPasswordRequest): Promise<{ message: string }> =>
  apiClient.post('/auth/reset-password', data).then((r) => r.data)

export const changePasswordApi = (data: ChangePasswordRequest): Promise<{ message: string }> =>
  apiClient.post('/auth/change-password', data).then((r) => r.data)

export const updateProfileApi = (data: Partial<UserProfile>): Promise<UserProfile> =>
  apiClient.patch('/auth/me', data).then((r) => r.data)

export const uploadProfilePhotoApi = (file: File): Promise<UserProfile> => {
  const formData = new FormData()
  formData.append('photo', file)
  return apiClient
    .post('/auth/me/photo', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    .then((r) => r.data)
}
