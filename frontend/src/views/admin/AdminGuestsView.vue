<script setup>
import { computed, onMounted, reactive, ref } from 'vue'

import { fetchEvents } from '../../services/events'
import { deleteGuest, fetchGuests, updateGuest } from '../../services/guests'
import { formatDateTime } from '../../utils/formatters'

const loading = ref(false)
const submitting = ref(false)
const deletingGuestId = ref(null)
const errorMessage = ref('')
const successMessage = ref('')
const events = ref([])
const guests = ref([])
const editingGuestId = ref(null)

const filters = reactive({
  search: '',
  event_id: '',
  tipo_evento: '',
  dni: '',
})
const form = reactive({
  event_id: '',
  nombre: '',
  apellido: '',
  fecha_nacimiento: '',
  numero: '',
  genero: '',
  dni: '',
})

const selectedGuest = computed(() =>
  guests.value.find((guest) => guest.id === editingGuestId.value) || null,
)
const editFormTitle = computed(() =>
  selectedGuest.value
    ? `Editar a ${selectedGuest.value.nombre} ${selectedGuest.value.apellido}`
    : 'Editar invitado',
)

function resolveEventName(eventId) {
  const event = events.value.find((item) => item.id === eventId)
  return event ? event.name : `Evento #${eventId}`
}

function resetForm() {
  editingGuestId.value = null
  form.event_id = ''
  form.nombre = ''
  form.apellido = ''
  form.fecha_nacimiento = ''
  form.numero = ''
  form.genero = ''
  form.dni = ''
}

function openEditForm(guest) {
  editingGuestId.value = guest.id
  form.event_id = String(guest.event_id)
  form.nombre = guest.nombre || ''
  form.apellido = guest.apellido || ''
  form.fecha_nacimiento = guest.fecha_nacimiento || ''
  form.numero = guest.numero || ''
  form.genero = guest.genero || ''
  form.dni = guest.dni || ''
  successMessage.value = ''
  errorMessage.value = ''
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function buildGuestPayload() {
  return {
    event_id: Number(form.event_id),
    nombre: form.nombre.trim(),
    apellido: form.apellido.trim(),
    fecha_nacimiento: form.fecha_nacimiento,
    numero: form.numero.trim(),
    genero: form.genero.trim(),
    dni: form.dni.trim(),
  }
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

async function handleUpdateGuest() {
  if (!editingGuestId.value) {
    return
  }

  submitting.value = true
  errorMessage.value = ''
  successMessage.value = ''

  try {
    const updatedGuest = await updateGuest(editingGuestId.value, buildGuestPayload())
    successMessage.value = `El invitado ${updatedGuest.nombre} ${updatedGuest.apellido} fue actualizado.`
    resetForm()
    await loadGuests()
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : 'No se pudo actualizar el invitado.'
  } finally {
    submitting.value = false
  }
}

async function handleDeleteGuest(guest) {
  const confirmed = window.confirm(
    `¿Eliminar a ${guest.nombre} ${guest.apellido} del evento ${resolveEventName(guest.event_id)}?`,
  )

  if (!confirmed) {
    return
  }

  deletingGuestId.value = guest.id
  errorMessage.value = ''
  successMessage.value = ''

  try {
    await deleteGuest(guest.id)
    successMessage.value = `El invitado ${guest.nombre} ${guest.apellido} fue eliminado.`

    if (editingGuestId.value === guest.id) {
      resetForm()
    }

    await loadGuests()
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : 'No se pudo eliminar el invitado.'
  } finally {
    deletingGuestId.value = null
  }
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

    <article v-if="editingGuestId" class="surface card-section guest-edit-card">
      <div>
        <p class="eyebrow">Edición</p>
        <h2 class="section-title">{{ editFormTitle }}</h2>
        <p class="muted">Actualiza los datos del invitado sin modificar su código de entrada.</p>
      </div>

      <form class="form-grid" @submit.prevent="handleUpdateGuest">
        <div class="field">
          <label for="guest-event">Evento</label>
          <select id="guest-event" v-model="form.event_id" required>
            <option disabled value="">Selecciona un evento</option>
            <option v-for="event in events" :key="event.id" :value="String(event.id)">
              {{ event.name }}
            </option>
          </select>
        </div>

        <div class="field">
          <label for="guest-dni">DNI</label>
          <input id="guest-dni" v-model="form.dni" maxlength="20" required />
        </div>

        <div class="field">
          <label for="guest-name">Nombre</label>
          <input id="guest-name" v-model="form.nombre" maxlength="100" required />
        </div>

        <div class="field">
          <label for="guest-lastname">Apellido</label>
          <input id="guest-lastname" v-model="form.apellido" maxlength="100" required />
        </div>

        <div class="field">
          <label for="guest-birth-date">Fecha de nacimiento</label>
          <input id="guest-birth-date" v-model="form.fecha_nacimiento" type="date" required />
        </div>

        <div class="field">
          <label for="guest-phone">Número</label>
          <input id="guest-phone" v-model="form.numero" maxlength="30" required />
        </div>

        <div class="field">
          <label for="guest-gender">Género</label>
          <select id="guest-gender" v-model="form.genero" required>
            <option disabled value="">Selecciona una opción</option>
            <option value="femenino">Femenino</option>
            <option value="masculino">Masculino</option>
            <option value="otro">Otro</option>
          </select>
        </div>

        <div class="actions-inline guest-edit-actions">
          <button class="button-primary" type="submit" :disabled="submitting">
            {{ submitting ? 'Guardando...' : 'Guardar cambios' }}
          </button>
          <button class="button-secondary" type="button" :disabled="submitting" @click="resetForm">
            Cancelar
          </button>
        </div>
      </form>
    </article>

    <div v-if="successMessage" class="message message--success">{{ successMessage }}</div>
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
              <th>Acciones</th>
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
              <td>
                <div class="table-actions">
                  <button class="button-secondary button-secondary--small" type="button" @click="openEditForm(guest)">
                    Editar
                  </button>
                  <button
                    class="button-danger button-danger--small"
                    type="button"
                    :disabled="deletingGuestId === guest.id"
                    @click="handleDeleteGuest(guest)"
                  >
                    {{ deletingGuestId === guest.id ? 'Eliminando...' : 'Eliminar' }}
                  </button>
                </div>
              </td>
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

.guest-edit-card {
  background:
    linear-gradient(180deg, rgba(239, 246, 255, 0.95), rgba(255, 255, 255, 0.98)),
    #ffffff;
}

.guest-edit-actions {
  grid-column: 1 / -1;
}

.table-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.button-secondary--small,
.button-danger--small {
  min-height: 36px;
  padding: 0 12px;
  border-radius: 10px;
  font-size: 0.92rem;
}

.button-danger {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 44px;
  padding: 0 16px;
  border: 1px solid #fecaca;
  border-radius: 12px;
  background: #fef2f2;
  color: #991b1b;
  font-weight: 700;
  transition:
    background-color 0.2s ease,
    border-color 0.2s ease,
    transform 0.2s ease;
}

.button-danger:hover {
  background: #fee2e2;
  border-color: #fca5a5;
  transform: translateY(-1px);
}

.button-danger:focus-visible {
  outline: 2px solid #ef4444;
  outline-offset: 2px;
}

.button-danger:disabled {
  opacity: 0.7;
  cursor: not-allowed;
  transform: none;
}

@media (max-width: 1199px) {
  .filters-grid {
    grid-template-columns: 1fr;
  }
}
</style>
