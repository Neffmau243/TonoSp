import { apiClient } from './http'

export async function fetchEvents(params = {}) {
  const { data } = await apiClient.get('/events', { params })
  return data
}

export async function createEvent(payload) {
  const { data } = await apiClient.post('/events', payload)
  return data
}

export async function updateEvent(eventId, payload) {
  const { data } = await apiClient.patch(`/events/${eventId}`, payload)
  return data
}
