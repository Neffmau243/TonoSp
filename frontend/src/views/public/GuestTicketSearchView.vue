<script setup>
import { ref, watch } from 'vue'
import { RouterLink, useRouter } from 'vue-router'

import { usePublicEventDisplay } from '../../composables/usePublicEventDisplay'
import { fetchPublicEvent, fetchPublicRegistrationByDni } from '../../services/public'

const props = defineProps({
  slug: {
    type: String,
    required: true,
  },
})

const router = useRouter()
const dniLength = 8
const event = ref(null)
const dni = ref('')
const isLoadingEvent = ref(false)
const isSearching = ref(false)
const eventError = ref('')
const lookupError = ref('')
const fieldError = ref('')
const hasSubmitted = ref(false)
const { eventBackdropUrl, eventDescription, eventMetaItems } = usePublicEventDisplay(event)

function sanitizeDigits(value) {
  return value.replace(/\D/g, '').slice(0, dniLength)
}

function validateDni() {
  fieldError.value =
    dni.value.length === dniLength ? '' : `El DNI debe tener ${dniLength} dígitos.`
  return !fieldError.value
}

function handleDniInput(inputEvent) {
  const sanitizedValue = sanitizeDigits(inputEvent.target.value)
  inputEvent.target.value = sanitizedValue
  dni.value = sanitizedValue

  if (hasSubmitted.value) {
    validateDni()
  }
}

async function loadEvent(slug) {
  isLoadingEvent.value = true
  eventError.value = ''

  try {
    event.value = await fetchPublicEvent(slug)
  } catch (error) {
    event.value = null
    eventError.value =
      error instanceof Error ? error.message : 'No se pudo cargar el evento.'
  } finally {
    isLoadingEvent.value = false
  }
}

async function handleSearch() {
  hasSubmitted.value = true
  lookupError.value = ''
  dni.value = sanitizeDigits(dni.value)

  if (!validateDni()) {
    return
  }

  isSearching.value = true

  try {
    const registration = await fetchPublicRegistrationByDni(props.slug, dni.value)
    const ticketCode = registration?.guest?.ticket_code

    if (!ticketCode) {
      throw new Error('No se encontró una entrada válida para ese DNI.')
    }

    await router.replace({
      name: 'public-registration-success',
      params: {
        slug: props.slug,
        ticketCode,
      },
    })
  } catch (error) {
    lookupError.value =
      error instanceof Error ? error.message : 'No se encontró una entrada para ese DNI.'
  } finally {
    isSearching.value = false
  }
}

watch(
  () => props.slug,
  (slug) => {
    void loadEvent(slug)
  },
  { immediate: true },
)
</script>

<template>
  <section v-if="eventError" class="surface card-section">
    <div class="message message--error">{{ eventError }}</div>
    <div class="actions-inline">
      <RouterLink class="button-secondary" :to="{ name: 'public-event', params: { slug } }">
        Volver al evento
      </RouterLink>
    </div>
  </section>

  <section v-else-if="isLoadingEvent" class="surface card-section">
    <div class="message message--info">Cargando información del evento...</div>
  </section>

  <section v-else-if="event" class="public-event-view public-event-view--lookup">
    <div v-if="eventBackdropUrl" class="public-event-view__backdrop" aria-hidden="true">
      <img class="public-event-view__image" :src="eventBackdropUrl" alt="" />
    </div>

    <div class="public-event-view__content">
      <div class="public-event-stack public-event-stack--lookup">
        <article class="surface card-section card-section--glass public-event-panel card-section--lookup">
          <div class="public-event-intro">
            <p class="eyebrow">Buscar entrada</p>
            <h1 class="section-title">{{ event.name }}</h1>
            <p v-if="eventDescription" class="muted">{{ eventDescription }}</p>
            <p v-if="eventMetaItems.length > 0" class="public-event-meta">
              <span v-for="item in eventMetaItems" :key="item">{{ item }}</span>
            </p>
          </div>

          <form class="ticket-lookup-form" novalidate @submit.prevent="handleSearch">
            <div class="field">
              <label for="lookup-dni">DNI registrado</label>
              <input
                id="lookup-dni"
                v-model="dni"
                :aria-describedby="fieldError ? 'lookup-dni-error' : undefined"
                :aria-invalid="Boolean(fieldError)"
                :class="{ 'input-error': fieldError }"
                autocomplete="off"
                inputmode="numeric"
                :maxlength="dniLength"
                pattern="[0-9]*"
                placeholder="70000001"
                required
                type="text"
                @blur="validateDni"
                @input="handleDniInput"
              />
              <p v-if="fieldError" id="lookup-dni-error" class="field-error">
                {{ fieldError }}
              </p>
            </div>

            <div v-if="lookupError" class="message message--error">{{ lookupError }}</div>

            <div class="ticket-lookup-actions">
              <button class="button-primary" type="submit" :disabled="isSearching">
                {{ isSearching ? 'Buscando...' : 'Ver mi entrada' }}
              </button>
              <RouterLink class="button-secondary" :to="{ name: 'public-event', params: { slug } }">
                Volver al registro
              </RouterLink>
            </div>
          </form>
        </article>
      </div>
    </div>
  </section>
</template>

<style scoped>
.public-event-stack--lookup {
  width: min(560px, 100%);
}

.ticket-lookup-form {
  display: grid;
  gap: 16px;
  width: 100%;
  text-align: left;
}

.ticket-lookup-actions {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 12px;
  align-items: center;
}

@media (max-width: 720px) {
  .ticket-lookup-actions {
    grid-template-columns: 1fr;
  }
}
</style>
