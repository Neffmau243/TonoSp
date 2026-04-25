<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'

import { fetchPublicRegistration } from '../../services/public'
import { formatDateTime } from '../../utils/formatters'

const props = defineProps({
  slug: {
    type: String,
    required: true,
  },
  ticketCode: {
    type: String,
    required: true,
  },
})

const registration = ref(null)
const isLoading = ref(false)
const errorMessage = ref('')

const event = computed(() => registration.value?.event || null)
const guest = computed(() => registration.value?.guest || null)
const confirmationBackdropUrl = computed(() => {
  const selectedUrl = event.value?.invitation_image_url || event.value?.background_image_url || ''
  if (!selectedUrl) {
    return ''
  }

  const cacheVersion = event.value?.updated_at || registration.value?.guest?.registered_at || ''
  if (!cacheVersion) {
    return selectedUrl
  }

  const separator = selectedUrl.includes('?') ? '&' : '?'
  return `${selectedUrl}${separator}v=${encodeURIComponent(cacheVersion)}`
})

const confirmationPosterStyle = computed(() => {
  if (!confirmationBackdropUrl.value) {
    return undefined
  }

  return {
    '--confirm-poster-image': `url("${confirmationBackdropUrl.value}")`,
  }
})

async function loadRegistration() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    registration.value = await fetchPublicRegistration(props.slug, props.ticketCode)
  } catch (error) {
    registration.value = null
    errorMessage.value =
      error instanceof Error ? error.message : 'No se pudo cargar el registro.'
  } finally {
    isLoading.value = false
  }
}

watch(
  () => [props.slug, props.ticketCode],
  () => {
    void loadRegistration()
  },
  { immediate: true },
)
</script>

<template>
  <section v-if="errorMessage" class="surface card-section">
    <div class="message message--error">{{ errorMessage }}</div>
    <div class="actions-inline">
      <RouterLink class="button-secondary" :to="{ name: 'public-event', params: { slug } }">
        Volver al evento
      </RouterLink>
    </div>
  </section>

  <section v-else-if="isLoading" class="surface card-section">
    <div class="message message--info">Cargando constancia de registro...</div>
  </section>

  <section v-else-if="event && guest" class="public-event-view public-event-view--confirm">
    <div v-if="confirmationBackdropUrl" class="public-event-view__backdrop" aria-hidden="true">
      <img class="public-event-view__image" :src="confirmationBackdropUrl" alt="" />
    </div>

    <div class="public-event-view__content">
      <div class="public-event-stack public-event-stack--confirm">
        <article
          class="surface card-section card-section--glass card-section--confirm"
          :style="confirmationPosterStyle"
        >
          <!--
          <div>
            <p class="eyebrow">Registro confirmado</p>
            <h2 class="section-title">{{ event.name }}</h2>
            <p class="muted">Tu registro fue procesado correctamente. Guarda estos datos como constancia.</p>
          </div>
          -->

          <!--
          <div class="stats-list">
            <div class="stats-row">
              <span>Tipo de evento</span>
              <strong>{{ event.tipo_evento }}</strong>
            </div>
            <div class="stats-row">
              <span>Fecha</span>
              <strong>{{ formatDateTime(event.fecha_evento) }}</strong>
            </div>
            <div class="stats-row">
              <span>Ubicación</span>
              <strong>{{ event.ubicacion || 'Por confirmar' }}</strong>
            </div>
          </div>
          -->

          <p class="confirm-guest-name">{{ guest.nombre }} {{ guest.apellido }}</p>

          <!--
          <div class="actions-inline">
            <RouterLink class="button-secondary" :to="{ name: 'public-event', params: { slug } }">
              Volver al evento
            </RouterLink>
          </div>
          -->
        </article>
      </div>
    </div>
  </section>

  <section v-else class="surface card-section">
    <div class="message message--error">No se encontró la constancia de registro.</div>
    <div class="actions-inline">
        <RouterLink class="button-secondary" :to="{ name: 'public-event', params: { slug } }">
          Volver al evento
        </RouterLink>
    </div>
  </section>
</template>
