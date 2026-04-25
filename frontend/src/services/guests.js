import { apiClient } from './http'

export async function fetchGuests(params = {}) {
  const { data } = await apiClient.get('/guests', { params })
  return data
}
