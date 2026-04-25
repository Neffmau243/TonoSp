import axios from 'axios'

import { getApiBaseUrl } from '../config/env'
import { clearAccessToken, getAccessToken } from './auth-storage'

export const apiClient = axios.create({
  baseURL: getApiBaseUrl(),
  headers: {
    Accept: 'application/json',
  },
})

apiClient.interceptors.request.use((config) => {
  const token = getAccessToken()

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status || null
    const detail =
      error.response?.data?.detail ||
      error.message ||
      'Ocurrió un error al conectar con el backend.'

    if (status === 401 && error.config?.url !== '/auth/login') {
      clearAccessToken()
    }

    const appError = new Error(detail)
    appError.status = status
    appError.payload = error.response?.data || null

    return Promise.reject(appError)
  },
)
