<script setup>
import { computed, onMounted, ref } from 'vue'

import { fetchEvents } from '../../services/events'
import { fetchGuests } from '../../services/guests'
import { formatDateTime } from '../../utils/formatters'

const loading = ref(false)
const errorMessage = ref('')
const events = ref([])
const guests = ref([])

const totalEvents = computed(() => events.value.length)
const totalGuests = computed(() => guests.value.length)
const publicEvents = computed(() => events.value.filter((event) => event.is_public).length)
const recentEvents = computed(() => events.value.slice(0, 3))

async function loadDashboard() {
  loading.value = true
  errorMessage.value = ''

  try {
    const [eventsResponse, guestsResponse] = await Promise.all([
      fetchEvents(),
      fetchGuests(),
    ])

    events.value = eventsResponse
    guests.value = guestsResponse
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : 'No se pudo cargar el panel.'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  void loadDashboard()
})
</script>

<template>
  <section class="stack-list">
    <div>
      <p class="eyebrow">Resumen</p>
      <h1 class="page-title">Panel administrativo</h1>
      <p class="muted">Vista general del sistema para revisar rápidamente su estado actual.</p>
    </div>

    <div v-if="errorMessage" class="message message--error">{{ errorMessage }}</div>

    <div class="metric-grid">
      <article class="surface metric-card">
        <span class="eyebrow">Eventos</span>
        <strong>{{ totalEvents }}</strong>
      </article>

      <article class="surface metric-card">
        <span class="eyebrow">Invitados</span>
        <strong>{{ totalGuests }}</strong>
      </article>

      <article class="surface metric-card">
        <span class="eyebrow">Eventos públicos</span>
        <strong>{{ publicEvents }}</strong>
      </article>
    </div>

    <article class="surface card-section">
      <div class="actions-inline dashboard-card-header">
        <div>
          <h2 class="section-title">Eventos recientes</h2>
          <p class="muted">Lista rápida de los eventos disponibles en el panel.</p>
        </div>

        <button class="button-secondary" type="button" @click="loadDashboard" :disabled="loading">
          {{ loading ? 'Actualizando...' : 'Actualizar' }}
        </button>
      </div>

      <div v-if="recentEvents.length === 0" class="empty-state">
        No hay eventos disponibles por el momento.
      </div>

      <div v-else class="stack-list">
        <article v-for="event in recentEvents" :key="event.id" class="surface card-section">
          <div class="actions-inline dashboard-card-header">
            <div>
              <h3 class="event-title">{{ event.name }}</h3>
              <p class="muted event-summary">
                {{ event.tipo_evento }} · {{ event.ubicacion || 'Ubicación pendiente' }}
              </p>
            </div>

            <span :class="['badge', event.is_public ? 'badge--success' : 'badge--neutral']">
              {{ event.is_public ? 'Público' : 'Privado' }}
            </span>
          </div>

          <div class="actions-inline">
            <span class="badge">Slug: {{ event.slug }}</span>
            <span class="badge">Invitados: {{ event.guest_count }}</span>
            <span class="badge">Fecha: {{ formatDateTime(event.fecha_evento) }}</span>
          </div>
        </article>
      </div>
    </article>
  </section>
</template>

<style scoped>
.dashboard-card-header {
  justify-content: space-between;
}

.event-title {
  margin: 0;
}

.event-summary {
  margin: 8px 0 0;
}
</style>
