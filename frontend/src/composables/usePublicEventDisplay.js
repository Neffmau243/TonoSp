import { computed } from 'vue'

import { formatDateTime } from '../utils/formatters'

export function usePublicEventDisplay(event) {
  const eventDescription = computed(() => {
    const description = event.value?.description?.trim() || ''
    const slug = event.value?.slug?.trim() || ''

    if (!description || description.toLowerCase() === slug.toLowerCase()) {
      return ''
    }

    return description
  })

  const eventMetaItems = computed(() => {
    if (!event.value) {
      return []
    }

    return [
      event.value.fecha_evento ? formatDateTime(event.value.fecha_evento) : '',
      event.value.ubicacion || '',
    ].filter(Boolean)
  })

  const eventBackdropUrl = computed(
    () => event.value?.background_image_url || event.value?.invitation_image_url || '',
  )

  return {
    eventBackdropUrl,
    eventDescription,
    eventMetaItems,
  }
}
