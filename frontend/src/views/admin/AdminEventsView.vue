<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { RouterLink } from 'vue-router'

import {
  createEventBackground,
  EVENT_BANNER_KIND,
  fetchEventBackgrounds,
  INVITATION_BANNER_KIND,
} from '../../services/backgrounds'
import { createEvent, fetchEvents, updateEvent } from '../../services/events'
import { formatDateTime } from '../../utils/formatters'

const loading = ref(false)
const submitting = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const events = ref([])
const formMode = ref('create')
const editingEventId = ref(null)
const currentBackgroundUrl = ref('')
const selectedBannerFile = ref(null)
const selectedBannerName = ref('')
const bannerInputKey = ref(0)
const bannerPreviewUrl = ref('')
const currentInvitationBackgroundUrl = ref('')
const selectedInvitationBannerFile = ref(null)
const selectedInvitationBannerName = ref('')
const invitationBannerInputKey = ref(0)
const invitationBannerPreviewUrl = ref('')

const form = reactive({
  name: '',
  slug: '',
  tipo_evento: 'boda',
  fecha_evento: '',
  ubicacion: '',
  description: '',
  is_public: true,
})

const totalGuests = computed(() =>
  events.value.reduce((total, event) => total + (event.guest_count || 0), 0),
)
const totalPublicEvents = computed(() => events.value.filter((event) => event.is_public).length)
const isEditing = computed(() => formMode.value === 'edit' && editingEventId.value !== null)
const formTitle = computed(() =>
  isEditing.value ? 'Editar evento seleccionado' : 'Crear un nuevo evento',
)
const formDescription = computed(() =>
  isEditing.value
    ? 'Actualiza la información pública y administrativa del evento sin salir de la vista.'
    : 'Crea eventos con slug público, tipo, fecha y ubicación según el flujo del proyecto.',
)
const submitLabel = computed(() =>
  submitting.value
    ? isEditing.value
      ? 'Guardando cambios...'
      : 'Creando evento...'
    : isEditing.value
      ? 'Guardar cambios'
      : 'Crear evento',
)

function resetForm() {
  form.name = ''
  form.slug = ''
  form.tipo_evento = 'boda'
  form.fecha_evento = ''
  form.ubicacion = ''
  form.description = ''
  form.is_public = true
  formMode.value = 'create'
  editingEventId.value = null
  currentBackgroundUrl.value = ''
  currentInvitationBackgroundUrl.value = ''
  clearSelectedBanner()
  clearSelectedInvitationBanner()
}

function slugify(value) {
  return value
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
}

function populateFormFromEvent(event) {
  form.name = event.name ?? ''
  form.slug = event.slug ?? ''
  form.tipo_evento = event.tipo_evento ?? ''
  form.fecha_evento = event.fecha_evento ? String(event.fecha_evento).slice(0, 16) : ''
  form.ubicacion = event.ubicacion ?? ''
  form.description = event.description ?? ''
  form.is_public = Boolean(event.is_public)
}

function openCreateForm() {
  resetForm()
  errorMessage.value = ''
}

function clearSelectedBanner() {
  selectedBannerFile.value = null
  selectedBannerName.value = ''
  if (bannerPreviewUrl.value) {
    URL.revokeObjectURL(bannerPreviewUrl.value)
  }
  bannerPreviewUrl.value = ''
  bannerInputKey.value += 1
}

function clearSelectedInvitationBanner() {
  selectedInvitationBannerFile.value = null
  selectedInvitationBannerName.value = ''
  if (invitationBannerPreviewUrl.value) {
    URL.revokeObjectURL(invitationBannerPreviewUrl.value)
  }
  invitationBannerPreviewUrl.value = ''
  invitationBannerInputKey.value += 1
}

function handleBannerChange(inputEvent) {
  const file = inputEvent.target.files?.[0] || null

  if (bannerPreviewUrl.value) {
    URL.revokeObjectURL(bannerPreviewUrl.value)
  }

  if (!file) {
    selectedBannerFile.value = null
    selectedBannerName.value = ''
    bannerPreviewUrl.value = ''
    return
  }

  selectedBannerFile.value = file
  selectedBannerName.value = file.name
  bannerPreviewUrl.value = URL.createObjectURL(file)
}

function handleInvitationBannerChange(inputEvent) {
  const file = inputEvent.target.files?.[0] || null

  if (invitationBannerPreviewUrl.value) {
    URL.revokeObjectURL(invitationBannerPreviewUrl.value)
  }

  if (!file) {
    selectedInvitationBannerFile.value = null
    selectedInvitationBannerName.value = ''
    invitationBannerPreviewUrl.value = ''
    return
  }

  selectedInvitationBannerFile.value = file
  selectedInvitationBannerName.value = file.name
  invitationBannerPreviewUrl.value = URL.createObjectURL(file)
}

function findActiveBackgroundByKind(backgrounds, kind) {
  return backgrounds.find((background) => background.kind === kind && background.is_active)
}

async function loadCurrentBackgrounds(eventId) {
  currentBackgroundUrl.value = ''
  currentInvitationBackgroundUrl.value = ''

  try {
    const backgrounds = await fetchEventBackgrounds(eventId)
    const activeEventBanner = findActiveBackgroundByKind(backgrounds, EVENT_BANNER_KIND)
    const activeInvitationBanner = findActiveBackgroundByKind(backgrounds, INVITATION_BANNER_KIND)

    currentBackgroundUrl.value = activeEventBanner?.image_url || ''
    currentInvitationBackgroundUrl.value = activeInvitationBanner?.image_url || ''
  } catch {
    currentBackgroundUrl.value = ''
    currentInvitationBackgroundUrl.value = ''
  }
}

async function openEditForm(event) {
  populateFormFromEvent(event)
  formMode.value = 'edit'
  editingEventId.value = event.id
  successMessage.value = ''
  errorMessage.value = ''
  clearSelectedBanner()
  clearSelectedInvitationBanner()
  await loadCurrentBackgrounds(event.id)
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function generateSlug() {
  form.slug = slugify(form.name || form.slug)
}

function buildPayload() {
  return {
    name: form.name.trim(),
    slug: form.slug.trim(),
    tipo_evento: form.tipo_evento.trim(),
    fecha_evento: form.fecha_evento ? `${form.fecha_evento}:00` : null,
    ubicacion: form.ubicacion.trim() || null,
    description: form.description.trim() || null,
    is_public: form.is_public,
  }
}

async function loadEvents() {
  loading.value = true

  try {
    events.value = await fetchEvents()
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : 'No se pudieron cargar los eventos.'
  } finally {
    loading.value = false
  }
}

async function handleSubmit() {
  submitting.value = true
  errorMessage.value = ''
  successMessage.value = ''

  try {
    const payload = buildPayload()
    let savedEvent = null
    const uploadMessages = []

    if (isEditing.value) {
      savedEvent = await updateEvent(editingEventId.value, payload)
      populateFormFromEvent(savedEvent)
    } else {
      savedEvent = await createEvent(payload)
    }

    if (selectedBannerFile.value && savedEvent) {
      try {
        const background = await createEventBackground(savedEvent.id, {
          name: `Banner ${savedEvent.name}`,
          kind: EVENT_BANNER_KIND,
          file: selectedBannerFile.value,
          isActive: true,
        })
        currentBackgroundUrl.value = background.image_url
        uploadMessages.push('El banner principal del evento también quedó actualizado.')
      } catch (error) {
        uploadMessages.push(
          error instanceof Error
            ? `El banner principal no se pudo subir: ${error.message}`
            : 'El banner principal no se pudo subir.',
        )
      }
    }

    if (selectedInvitationBannerFile.value && savedEvent) {
      try {
        const background = await createEventBackground(savedEvent.id, {
          name: `Invitacion ${savedEvent.name}`,
          kind: INVITATION_BANNER_KIND,
          file: selectedInvitationBannerFile.value,
          isActive: true,
        })
        currentInvitationBackgroundUrl.value = background.image_url
        uploadMessages.push('La imagen de invitación también quedó actualizada.')
      } catch (error) {
        uploadMessages.push(
          error instanceof Error
            ? `La imagen de invitación no se pudo subir: ${error.message}`
            : 'La imagen de invitación no se pudo subir.',
        )
      }
    }

    if (savedEvent) {
      const uploadSummary = uploadMessages.length > 0 ? ` ${uploadMessages.join(' ')}` : ''
      successMessage.value = isEditing.value
        ? `El evento "${savedEvent.name}" fue actualizado.${uploadSummary}`
        : `El evento "${savedEvent.name}" fue creado correctamente.${uploadSummary}`
    }

    if (isEditing.value && savedEvent) {
      editingEventId.value = savedEvent.id
    } else {
      resetForm()
    }

    await loadEvents()
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : 'No se pudo guardar el evento.'
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  void loadEvents()
})
</script>

<template>
  <section class="stack-list">
    <div class="section-hero">
      <div class="section-hero__copy">
        <p class="eyebrow">Eventos</p>
        <h1 class="page-title">Listado de eventos</h1>
        <p class="muted">
          Administra el catálogo completo: crea nuevos eventos, afina la visibilidad pública y
          ajusta la información principal sin salir del panel.
        </p>
      </div>

      <div class="actions-inline">
        <button class="button-primary" type="button" @click="openCreateForm">
          Nuevo evento
        </button>
        <button class="button-secondary" type="button" @click="loadEvents" :disabled="loading">
          {{ loading ? 'Actualizando...' : 'Actualizar listado' }}
        </button>
      </div>
    </div>

    <div class="metric-grid metric-grid--compact">
      <article class="surface metric-card">
        <span class="eyebrow">Eventos totales</span>
        <strong>{{ events.length }}</strong>
      </article>
      <article class="surface metric-card">
        <span class="eyebrow">Eventos públicos</span>
        <strong>{{ totalPublicEvents }}</strong>
      </article>
      <article class="surface metric-card">
        <span class="eyebrow">Invitados acumulados</span>
        <strong>{{ totalGuests }}</strong>
      </article>
    </div>

    <div v-if="successMessage" class="message message--success">{{ successMessage }}</div>
    <div v-if="errorMessage" class="message message--error">{{ errorMessage }}</div>

    <div class="admin-two-column">
      <article class="surface card-section event-form-card">
        <div class="stack-list">
          <div>
            <p class="eyebrow">{{ isEditing ? 'Edición' : 'Nuevo registro' }}</p>
            <h2 class="section-title">{{ formTitle }}</h2>
            <p class="muted">{{ formDescription }}</p>
          </div>

          <form class="stack-list" @submit.prevent="handleSubmit">
            <div class="form-grid">
              <div class="field">
                <label for="event-name">Nombre del evento</label>
                <input
                  id="event-name"
                  v-model="form.name"
                  placeholder="Boda de Chris y Alex"
                  required
                />
              </div>

              <div class="field">
                <label for="event-type">Tipo de evento</label>
                <input
                  id="event-type"
                  v-model="form.tipo_evento"
                  placeholder="boda, conferencia, quinceañero..."
                  required
                />
              </div>

              <div class="field field--full">
                <div class="label-inline">
                  <label for="event-slug">Slug público</label>
                  <button class="button-secondary button-secondary--small" type="button" @click="generateSlug">
                    Generar slug
                  </button>
                </div>
                <input
                  id="event-slug"
                  v-model="form.slug"
                  placeholder="boda-chris-alex-2026"
                  required
                />
              </div>

              <div class="field">
                <label for="event-date">Fecha del evento</label>
                <input id="event-date" v-model="form.fecha_evento" type="datetime-local" />
              </div>

              <div class="field">
                <label for="event-location">Ubicación</label>
                <input id="event-location" v-model="form.ubicacion" placeholder="Lima, Perú" />
              </div>

              <div class="field field--full">
                <label for="event-description">Descripción</label>
                <textarea
                  id="event-description"
                  v-model="form.description"
                  placeholder="Contexto, estilo del evento o mensaje principal para la página pública."
                />
              </div>
            </div>

            <label class="toggle-card" for="event-public">
              <div>
                <strong>Evento público</strong>
                <p class="muted">
                  Si está activo, la landing pública del evento quedará visible para registro.
                </p>
              </div>
              <input id="event-public" v-model="form.is_public" class="toggle-card__input" type="checkbox" />
            </label>

            <div class="field field--full">
              <label for="event-banner">Banner principal del evento</label>
              <input
                :key="bannerInputKey"
                id="event-banner"
                accept="image/*"
                type="file"
                @change="handleBannerChange"
              />
              <p class="muted">
                Este banner se usa como imagen principal en la página pública del evento.
              </p>
            </div>

            <div v-if="selectedBannerName || currentBackgroundUrl || bannerPreviewUrl" class="banner-preview-card">
              <div class="banner-preview-card__copy">
                <p class="eyebrow">Vista previa del banner</p>
                <strong>{{ selectedBannerName || 'Banner actual del evento' }}</strong>
                <p class="muted">
                  {{
                    selectedBannerName
                      ? 'Se subirá como fondo activo cuando guardes el evento.'
                      : 'Este es el banner activo que verá la página pública.'
                  }}
                </p>
              </div>
              <div
                class="banner-preview-card__media"
                :style="{
                  backgroundImage: `linear-gradient(180deg, rgba(15, 23, 42, 0.18), rgba(15, 23, 42, 0.62)), url(${bannerPreviewUrl || currentBackgroundUrl})`,
                }"
              />
            </div>

            <div class="field field--full">
              <label for="event-invitation-banner">Imagen de la invitación generada</label>
              <input
                :key="invitationBannerInputKey"
                id="event-invitation-banner"
                accept="image/*"
                type="file"
                @change="handleInvitationBannerChange"
              />
              <p class="muted">
                Esta imagen se usa en la confirmación e invitación visual que ve el invitado al registrarse.
              </p>
            </div>

            <div
              v-if="
                selectedInvitationBannerName ||
                currentInvitationBackgroundUrl ||
                invitationBannerPreviewUrl
              "
              class="banner-preview-card"
            >
              <div class="banner-preview-card__copy">
                <p class="eyebrow">Vista previa de la invitación</p>
                <strong>{{ selectedInvitationBannerName || 'Imagen actual de invitación' }}</strong>
                <p class="muted">
                  {{
                    selectedInvitationBannerName
                      ? 'Se subirá como imagen activa de la invitación cuando guardes el evento.'
                      : 'Esta es la imagen activa que usará la invitación generada del invitado.'
                  }}
                </p>
              </div>
              <div
                class="banner-preview-card__media"
                :style="{
                  backgroundImage: `linear-gradient(180deg, rgba(15, 23, 42, 0.18), rgba(15, 23, 42, 0.62)), url(${invitationBannerPreviewUrl || currentInvitationBackgroundUrl})`,
                }"
              />
            </div>

            <div class="actions-inline">
              <button class="button-primary" type="submit" :disabled="submitting">
                {{ submitLabel }}
              </button>
              <button
                v-if="isEditing"
                class="button-secondary"
                type="button"
                :disabled="submitting"
                @click="openCreateForm"
              >
                Cancelar edición
              </button>
            </div>
          </form>
        </div>
      </article>

      <article class="surface card-section">
        <div class="section-hero section-hero--table">
          <div>
            <h2 class="section-title">Eventos registrados</h2>
            <p class="muted">Edita cualquier evento desde la tabla o abre su página pública.</p>
          </div>
        </div>

        <div v-if="events.length === 0" class="empty-state">
          No hay eventos registrados en este momento.
        </div>

        <div v-else class="table-wrapper">
          <table class="data-table">
            <thead>
              <tr>
                <th>Evento</th>
                <th>Tipo</th>
                <th>Fecha</th>
                <th>Ubicación</th>
                <th>Invitados</th>
                <th>Estado</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="event in events" :key="event.id">
                <td>
                  <strong>{{ event.name }}</strong>
                  <div class="muted">Slug: {{ event.slug }}</div>
                </td>
                <td>{{ event.tipo_evento }}</td>
                <td>{{ formatDateTime(event.fecha_evento) }}</td>
                <td>{{ event.ubicacion || 'Por definir' }}</td>
                <td>{{ event.guest_count }}</td>
                <td>
                  <span :class="['badge', event.is_public ? 'badge--success' : 'badge--neutral']">
                    {{ event.is_public ? 'Visible' : 'Privado' }}
                  </span>
                </td>
                <td>
                  <div class="table-actions">
                    <button class="button-secondary button-secondary--small" type="button" @click="openEditForm(event)">
                      Editar
                    </button>
                    <RouterLink
                      v-if="event.is_public"
                      class="nav-chip nav-chip--small"
                      :to="{ name: 'public-event', params: { slug: event.slug } }"
                    >
                      Ver landing
                    </RouterLink>
                    <span v-else class="badge badge--neutral">Privado</span>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </article>
    </div>
  </section>
</template>

<style scoped>
.section-hero {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 16px;
  flex-wrap: wrap;
}

.section-hero__copy {
  max-width: 760px;
}

.section-hero--table {
  align-items: center;
}

.admin-two-column {
  display: grid;
  grid-template-columns: minmax(320px, 420px) minmax(0, 1fr);
  gap: 24px;
  align-items: start;
}

.event-form-card {
  position: sticky;
  top: 104px;
  background:
    linear-gradient(180deg, rgba(239, 246, 255, 0.95), rgba(255, 255, 255, 0.98)),
    #ffffff;
}

.label-inline {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.button-secondary--small,
.nav-chip--small {
  min-height: 36px;
  padding: 0 12px;
  border-radius: 10px;
  font-size: 0.92rem;
}

.toggle-card {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: center;
  padding: 16px 18px;
  border-radius: 16px;
  border: 1px solid #cbd5e1;
  background: #f8fbff;
}

.toggle-card strong {
  color: #0f172a;
}

.toggle-card p {
  margin: 6px 0 0;
}

.toggle-card__input {
  width: 22px;
  min-height: 22px;
  accent-color: #0f172a;
}

.table-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.banner-preview-card {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 172px;
  gap: 16px;
  align-items: stretch;
  padding: 18px;
  border: 1px solid #d8e0ec;
  border-radius: 18px;
  background:
    linear-gradient(180deg, rgba(248, 250, 252, 0.96), rgba(239, 246, 255, 0.92)),
    #ffffff;
}

.banner-preview-card__copy {
  display: grid;
  gap: 8px;
}

.banner-preview-card__copy strong {
  color: #0f172a;
}

.banner-preview-card__copy p {
  margin: 0;
}

.banner-preview-card__media {
  min-height: 132px;
  border-radius: 16px;
  background-color: #0f172a;
  background-size: cover;
  background-position: center;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.24);
}

@media (max-width: 1199px) {
  .admin-two-column {
    grid-template-columns: 1fr;
  }

  .event-form-card {
    position: static;
  }
}

@media (max-width: 720px) {
  .banner-preview-card {
    grid-template-columns: 1fr;
  }

  .banner-preview-card__media {
    min-height: 180px;
  }
}
</style>
