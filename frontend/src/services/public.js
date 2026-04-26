import { apiClient } from './http'

export async function fetchPublicEvents(params = {}) {
  const { data } = await apiClient.get('/public/events', { params })
  return data
}

export async function fetchPublicEvent(slug) {
  const { data } = await apiClient.get(`/public/events/${slug}`)
  return data
}

export async function registerPublicGuest(slug, payload) {
  const { data } = await apiClient.post(`/public/events/${slug}/register`, payload)
  return data
}

export async function fetchPublicRegistration(slug, ticketCode) {
  const { data } = await apiClient.get(`/public/events/${slug}/registrations/${ticketCode}`)
  return data
}

export async function fetchPublicRegistrationByDni(slug, dni) {
  const { data } = await apiClient.get(`/public/events/${slug}/registrations/by-dni/${dni}`)
  return data
}
