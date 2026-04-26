<script setup>
import { reactive, ref, watch } from 'vue'
import { RouterLink, useRouter } from 'vue-router'

import { usePublicEventDisplay } from '../../composables/usePublicEventDisplay'
import { fetchPublicEvent, registerPublicGuest } from '../../services/public'

const props = defineProps({
  slug: {
    type: String,
    required: true,
  },
})

const router = useRouter()
const event = ref(null)
const isLoadingEvent = ref(false)
const isSubmitting = ref(false)
const eventError = ref('')
const submitError = ref('')
const hasSubmitted = ref(false)
const { eventBackdropUrl, eventDescription, eventMetaItems } = usePublicEventDisplay(event)

const form = reactive({
  nombre: '',
  apellido: '',
  fecha_nacimiento: '',
  numero: '',
  genero: '',
  dni: '',
})
const fieldErrors = reactive({
  nombre: '',
  apellido: '',
  fecha_nacimiento: '',
  numero: '',
  genero: '',
  dni: '',
})
const touchedFields = reactive({
  nombre: false,
  apellido: false,
  fecha_nacimiento: false,
  numero: false,
  genero: false,
  dni: false,
})
const nameMaxLength = 60
const phoneLength = 9
const dniLength = 8
const todayInputValue = toDateInputValue(new Date())
const minBirthDateValue = toDateInputValue(createMinimumBirthDate())

function toDateInputValue(date) {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')

  return `${year}-${month}-${day}`
}

function createMinimumBirthDate() {
  const date = new Date()
  date.setFullYear(date.getFullYear() - 120)
  return date
}

function parseDateInput(value) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) {
    return null
  }

  const [year, month, day] = value.split('-').map(Number)
  const parsedDate = new Date(year, month - 1, day)

  if (
    parsedDate.getFullYear() !== year ||
    parsedDate.getMonth() !== month - 1 ||
    parsedDate.getDate() !== day
  ) {
    return null
  }

  return parsedDate
}

function sanitizeName(value) {
  return value
    .normalize('NFC')
    .replace(/[^\p{L}\p{M}\s'-]/gu, '')
    .replace(/\s{2,}/g, ' ')
    .slice(0, nameMaxLength)
}

function normalizeName(value) {
  return sanitizeName(value).trim().replace(/\s+/g, ' ')
}

function sanitizeDigits(value, maxLength) {
  return value.replace(/\D/g, '').slice(0, maxLength)
}

function validateName(field, label) {
  const value = normalizeName(form[field])
  const letterCount = value.match(/\p{L}/gu)?.length || 0

  if (!value) {
    return `Ingresa tu ${label.toLowerCase()}.`
  }

  if (letterCount < 2) {
    return `${label} debe tener al menos 2 letras.`
  }

  return ''
}

function validateBirthDate() {
  const selectedDate = parseDateInput(form.fecha_nacimiento)
  const today = parseDateInput(todayInputValue)
  const minimumDate = parseDateInput(minBirthDateValue)

  if (!form.fecha_nacimiento) {
    return 'Ingresa tu fecha de nacimiento.'
  }

  if (!selectedDate) {
    return 'Ingresa una fecha válida.'
  }

  if (selectedDate > today) {
    return 'La fecha de nacimiento no puede ser futura.'
  }

  if (selectedDate < minimumDate) {
    return 'Ingresa una fecha de nacimiento real.'
  }

  return ''
}

function validateField(field) {
  const validators = {
    nombre: () => validateName('nombre', 'Nombre'),
    apellido: () => validateName('apellido', 'Apellido'),
    fecha_nacimiento: validateBirthDate,
    numero: () =>
      form.numero.length === phoneLength ? '' : `El número debe tener ${phoneLength} dígitos.`,
    genero: () => (form.genero ? '' : 'Selecciona tu género.'),
    dni: () => (form.dni.length === dniLength ? '' : `El DNI debe tener ${dniLength} dígitos.`),
  }

  fieldErrors[field] = validators[field]()
  return !fieldErrors[field]
}

function validateVisibleField(field) {
  if (touchedFields[field] || hasSubmitted.value) {
    validateField(field)
  }
}

function touchField(field) {
  touchedFields[field] = true
  validateField(field)
}

function validateForm() {
  Object.keys(fieldErrors).forEach((field) => {
    touchedFields[field] = true
    validateField(field)
  })

  return Object.values(fieldErrors).every((message) => !message)
}

function handleNameInput(field, inputEvent) {
  const sanitizedValue = sanitizeName(inputEvent.target.value)
  inputEvent.target.value = sanitizedValue
  form[field] = sanitizedValue
  validateVisibleField(field)
}

function handleDigitsInput(field, maxLength, inputEvent) {
  const sanitizedValue = sanitizeDigits(inputEvent.target.value, maxLength)
  inputEvent.target.value = sanitizedValue
  form[field] = sanitizedValue
  validateVisibleField(field)
}

function resetForm() {
  form.nombre = ''
  form.apellido = ''
  form.fecha_nacimiento = ''
  form.numero = ''
  form.genero = ''
  form.dni = ''
  hasSubmitted.value = false

  Object.keys(fieldErrors).forEach((field) => {
    fieldErrors[field] = ''
    touchedFields[field] = false
  })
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

async function handleSubmit() {
  hasSubmitted.value = true
  submitError.value = ''

  form.nombre = normalizeName(form.nombre)
  form.apellido = normalizeName(form.apellido)
  form.numero = sanitizeDigits(form.numero, phoneLength)
  form.dni = sanitizeDigits(form.dni, dniLength)

  if (!validateForm()) {
    return
  }

  isSubmitting.value = true

  try {
    const guest = await registerPublicGuest(props.slug, { ...form })
    resetForm()
    await router.push({
      name: 'public-registration-success',
      params: {
        slug: props.slug,
        ticketCode: guest.ticket_code,
      },
    })
  } catch (error) {
    submitError.value =
      error instanceof Error ? error.message : 'No se pudo completar el registro.'
  } finally {
    isSubmitting.value = false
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
  </section>

  <section v-else-if="isLoadingEvent" class="surface card-section">
    <div class="message message--info">Cargando información del evento...</div>
  </section>

  <section v-else-if="event" class="public-event-view public-event-view--form">
    <div v-if="eventBackdropUrl" class="public-event-view__backdrop" aria-hidden="true">
      <img class="public-event-view__image" :src="eventBackdropUrl" alt="" />
    </div>

    <div class="public-event-view__content">
      <div class="public-event-stack">
        <article class="surface card-section card-section--glass public-event-panel card-section--event-form">
          <div class="public-event-intro">
            <p class="eyebrow">Registro de invitado</p>
            <h1 class="section-title">{{ event.name }}</h1>
            <p v-if="eventDescription" class="muted">{{ eventDescription }}</p>
            <p v-if="eventMetaItems.length > 0" class="public-event-meta">
              <span v-for="item in eventMetaItems" :key="item">{{ item }}</span>
            </p>
            <div class="event-access-actions">
              <RouterLink
                class="button-secondary ticket-lookup-link"
                :to="{ name: 'public-ticket-search', params: { slug: props.slug } }"
              >
                Buscar entrada
              </RouterLink>
            </div>
          </div>

          <form class="form-grid guest-registration-form" novalidate @submit.prevent="handleSubmit">
            <div class="field">
              <label for="nombre">Nombre</label>
              <input
                id="nombre"
                v-model="form.nombre"
                :aria-describedby="fieldErrors.nombre ? 'nombre-error' : undefined"
                :aria-invalid="Boolean(fieldErrors.nombre)"
                :class="{ 'input-error': fieldErrors.nombre }"
                autocomplete="given-name"
                :maxlength="nameMaxLength"
                required
                @blur="touchField('nombre')"
                @input="handleNameInput('nombre', $event)"
              />
              <p v-if="fieldErrors.nombre" id="nombre-error" class="field-error">
                {{ fieldErrors.nombre }}
              </p>
            </div>

            <div class="field">
              <label for="apellido">Apellido</label>
              <input
                id="apellido"
                v-model="form.apellido"
                :aria-describedby="fieldErrors.apellido ? 'apellido-error' : undefined"
                :aria-invalid="Boolean(fieldErrors.apellido)"
                :class="{ 'input-error': fieldErrors.apellido }"
                autocomplete="family-name"
                :maxlength="nameMaxLength"
                required
                @blur="touchField('apellido')"
                @input="handleNameInput('apellido', $event)"
              />
              <p v-if="fieldErrors.apellido" id="apellido-error" class="field-error">
                {{ fieldErrors.apellido }}
              </p>
            </div>

            <div class="field">
              <label for="fecha_nacimiento">Fecha de nacimiento</label>
              <input
                id="fecha_nacimiento"
                v-model="form.fecha_nacimiento"
                :aria-describedby="fieldErrors.fecha_nacimiento ? 'fecha-nacimiento-error' : undefined"
                :aria-invalid="Boolean(fieldErrors.fecha_nacimiento)"
                :class="{ 'input-error': fieldErrors.fecha_nacimiento }"
                :max="todayInputValue"
                :min="minBirthDateValue"
                type="date"
                required
                @blur="touchField('fecha_nacimiento')"
                @change="touchField('fecha_nacimiento')"
              />
              <p
                v-if="fieldErrors.fecha_nacimiento"
                id="fecha-nacimiento-error"
                class="field-error"
              >
                {{ fieldErrors.fecha_nacimiento }}
              </p>
            </div>

            <div class="field">
              <label for="numero">Número de celular</label>
              <input
                id="numero"
                v-model="form.numero"
                :aria-describedby="fieldErrors.numero ? 'numero-error' : undefined"
                :aria-invalid="Boolean(fieldErrors.numero)"
                :class="{ 'input-error': fieldErrors.numero }"
                autocomplete="tel-national"
                inputmode="numeric"
                :maxlength="phoneLength"
                pattern="[0-9]*"
                required
                type="text"
                @blur="touchField('numero')"
                @input="handleDigitsInput('numero', phoneLength, $event)"
              />
              <p v-if="fieldErrors.numero" id="numero-error" class="field-error">
                {{ fieldErrors.numero }}
              </p>
            </div>

            <div class="field">
              <label for="genero">Género</label>
              <select
                id="genero"
                v-model="form.genero"
                :aria-describedby="fieldErrors.genero ? 'genero-error' : undefined"
                :aria-invalid="Boolean(fieldErrors.genero)"
                :class="{ 'input-error': fieldErrors.genero }"
                required
                @blur="touchField('genero')"
                @change="touchField('genero')"
              >
                <option disabled value="">Selecciona una opción</option>
                <option value="femenino">Femenino</option>
                <option value="masculino">Masculino</option>
                <option value="otro">Otro</option>
              </select>
              <p v-if="fieldErrors.genero" id="genero-error" class="field-error">
                {{ fieldErrors.genero }}
              </p>
            </div>

            <div class="field">
              <label for="dni">DNI</label>
              <input
                id="dni"
                v-model="form.dni"
                :aria-describedby="fieldErrors.dni ? 'dni-error' : undefined"
                :aria-invalid="Boolean(fieldErrors.dni)"
                :class="{ 'input-error': fieldErrors.dni }"
                autocomplete="off"
                inputmode="numeric"
                :maxlength="dniLength"
                pattern="[0-9]*"
                required
                type="text"
                @blur="touchField('dni')"
                @input="handleDigitsInput('dni', dniLength, $event)"
              />
              <p v-if="fieldErrors.dni" id="dni-error" class="field-error">
                {{ fieldErrors.dni }}
              </p>
            </div>

            <div v-if="submitError" class="field field--full">
              <div class="message message--error">{{ submitError }}</div>
            </div>

            <div class="field field--full">
              <button class="button-primary" type="submit" :disabled="isSubmitting">
                {{ isSubmitting ? 'Registrando...' : 'Registrar invitado' }}
              </button>
            </div>
          </form>
        </article>
      </div>
    </div>
  </section>
</template>

<style scoped>
.public-event-stack {
  width: min(720px, 100%);
}

.event-access-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 6px;
}

.ticket-lookup-link {
  min-height: 40px;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.05);
}

.guest-registration-form {
  width: 100%;
  gap: 14px 16px;
}

.card-section--event-form .field--full {
  margin-top: 4px;
}

.card-section--event-form .button-primary {
  width: 100%;
}

@media (max-width: 720px) {
  .guest-registration-form {
    gap: 12px;
  }
}
</style>
