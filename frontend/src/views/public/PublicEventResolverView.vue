<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import { fetchPublicEvents } from '../../services/public'

const router = useRouter()
const isLoading = ref(true)
const emptyMessage = ref('')
const errorMessage = ref('')

async function resolveEvent() {
  isLoading.value = true
  emptyMessage.value = ''
  errorMessage.value = ''

  try {
    const events = await fetchPublicEvents({ limit: 1 })

    if (events.length === 0) {
      emptyMessage.value = 'No hay eventos disponibles por el momento.'
      return
    }

    await router.replace({
      name: 'public-event',
      params: { slug: events[0].slug },
    })
  } catch (error) {
    errorMessage.value =
      error instanceof Error && error.message
        ? 'No pudimos cargar los eventos disponibles en este momento.'
        : 'No pudimos cargar los eventos disponibles en este momento.'
  } finally {
    isLoading.value = false
  }
}

void resolveEvent()
</script>

<template>
  <section v-if="errorMessage" class="surface card-section">
    <div class="message message--error">{{ errorMessage }}</div>
  </section>

  <section v-else-if="emptyMessage" class="surface card-section">
    <div class="message message--info">{{ emptyMessage }}</div>
  </section>

  <section v-else class="surface card-section">
    <div class="message message--info">
      {{ isLoading ? 'Buscando el evento público disponible...' : 'Redirigiendo al evento...' }}
    </div>
  </section>
</template>
