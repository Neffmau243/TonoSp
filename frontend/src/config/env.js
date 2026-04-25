const DEFAULT_API_BASE_URL = 'http://localhost:8000/api/v1'
const DEFAULT_APP_NAME = 'CHris Frontend'

export function getApiBaseUrl() {
  return import.meta.env.VITE_API_BASE_URL || DEFAULT_API_BASE_URL
}

export function getAppName() {
  return import.meta.env.VITE_APP_NAME || DEFAULT_APP_NAME
}
