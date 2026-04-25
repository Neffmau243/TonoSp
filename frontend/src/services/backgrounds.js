import { apiClient } from './http'

export const EVENT_BANNER_KIND = 'event_banner'
export const INVITATION_BANNER_KIND = 'invitation_banner'

export async function fetchEventBackgrounds(eventId) {
  const { data } = await apiClient.get(`/events/${eventId}/backgrounds`)
  return data
}

export async function createEventBackground(
  eventId,
  { name, kind = EVENT_BANNER_KIND, file, isActive = true },
) {
  const formData = new FormData()
  formData.append('name', name)
  formData.append('kind', kind)
  formData.append('is_active', String(isActive))
  formData.append('file', file)

  const { data } = await apiClient.post(`/events/${eventId}/backgrounds`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })

  return data
}
