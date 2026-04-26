import { apiClient } from './http'

export async function fetchGuests(params = {}) {
  const { data } = await apiClient.get('/guests', { params })
  return data
}

export async function updateGuest(guestId, payload) {
  const { data } = await apiClient.patch(`/guests/${guestId}`, payload)
  return data
}

export async function deleteGuest(guestId) {
  await apiClient.delete(`/guests/${guestId}`)
}
