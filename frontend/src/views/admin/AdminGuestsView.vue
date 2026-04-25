<script setup>
import { onMounted, reactive, ref } from 'vue'

import { fetchEvents } from '../../services/events'
import { fetchGuests } from '../../services/guests'
import { formatDateTime } from '../../utils/formatters'

const loading = ref(false)
const errorMessage = ref('')
const events = ref([])
const guests = ref([])

const filters = reactive({
  search: '',
  event_id: '',
  tipo_evento: '',
  dni: '',
})

function resolveEventName(eventId) {
  const event = events.value.find((item) => item.id === eventId)
  return event ? event.name : `Evento #${eventId}`
}

function buildGuestFilters() {
  const params = {}

  if (filters.search.trim()) {
    params.search = filters.search.trim()
  }

  if (filters.event_id) {
    params.event_id = filters.event_id
  }

  if (filters.tipo_evento.trim()) {
    params.tipo_evento = filters.tipo_evento.trim()
  }

  if (filters.dni.trim()) {
    params.dni = filters.dni.trim()
  }

  return params
}

async function loadGuests() {
  loading.value = true
  errorMessage.value = ''

  try {
    guests.value = await fetchGuests(buildGuestFilters())
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : 'No se pudo cargar la lista de invitados.'
  } finally {
    loading.value = false
  }
}

async function clearFilters() {
  filters.search = ''
  filters.event_id = ''
  filters.tipo_evento = ''
  filters.dni = ''
  await loadGuests()
}

onMounted(async () => {
  try {
    events.value = await fetchEvents()
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : 'No se pudieron cargar los eventos.'
  }

  await loadGuests()
})
</script>

<template>
  <section class="stack-list">
    <div>
      <p class="eyebrow">Invitados</p>
      <h1 class="page-title">Listado de invitados</h1>
      <p class="muted">Consulta invitados por nombre, evento, tipo de evento o DNI.</p>
    </div>

    <article class="surface card-section">
      <form class="filters-grid" @submit.prevent="loadGuests">
        <div class="field field--full">
          <label for="search">Buscar por nombre o apellido</label>
          <input
            id="search"
            v-model="filters.search"
            placeholder="Chris, Lucia, Tester..."
          />
        </div>

        <div class="field">
          <label for="event_id">Evento</label>
          <select id="event_id" v-model="filters.event_id">
            <option value="">Todos</option>
            <option v-for="event in events" :key="event.id" :value="String(event.id)">
              {{ event.name }}
            </option>
          </select>
        </div>

        <div class="field">
          <label for="tipo_evento">Tipo de evento</label>
          <input id="tipo_evento" v-model="filters.tipo_evento" placeholder="boda" />
        </div>

        <div class="field">
          <label for="dni">DNI</label>
          <input id="dni" v-model="filters.dni" placeholder="70000001" />
        </div>

        <div class="actions-inline">
          <button class="button-primary" type="submit" :disabled="loading">
            {{ loading ? 'Filtrando...' : 'Aplicar filtros' }}
          </button>
          <button class="button-secondary" type="button" @click="clearFilters" :disabled="loading">
            Limpiar
          </button>
        </div>
      </form>
    </article>

    <div v-if="errorMessage" class="message message--error">{{ errorMessage }}</div>

    <article class="surface card-section">
      <div v-if="guests.length === 0" class="empty-state">
        No hay invitados para los filtros actuales.
      </div>

      <div v-else class="table-wrapper">
        <table class="data-table">
          <thead>
            <tr>
              <th>Invitado</th>
              <th>Evento</th>
              <th>DNI</th>
              <th>Género</th>
              <th>Número</th>
              <th>Ticket</th>
              <th>Registrado</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="guest in guests" :key="guest.id">
              <td>
                <strong>{{ guest.nombre }} {{ guest.apellido }}</strong>
                <div class="muted">Nacimiento: {{ guest.fecha_nacimiento }}</div>
              </td>
              <td>{{ resolveEventName(guest.event_id) }}</td>
              <td>{{ guest.dni }}</td>
              <td>{{ guest.genero }}</td>
              <td>{{ guest.numero }}</td>
              <td>
                <span class="badge">{{ guest.ticket_code }}</span>
              </td>
              <td>{{ formatDateTime(guest.registered_at) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </article>
  </section>
</template>

<style scoped>
.filters-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  align-items: end;
}

@media (max-width: 1199px) {
  .filters-grid {
    grid-template-columns: 1fr;
  }
}
</style>
