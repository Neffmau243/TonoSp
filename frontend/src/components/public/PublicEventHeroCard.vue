<script setup>
import { computed } from 'vue'

import { formatDateTime } from '../../utils/formatters'

const props = defineProps({
  event: {
    type: Object,
    required: true,
  },
  eyebrow: {
    type: String,
    default: 'Evento público',
  },
  description: {
    type: String,
    default: '',
  },
  backgroundImageUrl: {
    type: String,
    default: '',
  },
  useOwnBackground: {
    type: Boolean,
    default: true,
  },
})

const heroStyle = computed(() => {
  if (!props.useOwnBackground) {
    return {}
  }

  const resolvedBackgroundImageUrl = props.backgroundImageUrl || props.event?.background_image_url

  if (!resolvedBackgroundImageUrl) {
    return {}
  }

  return {
    backgroundImage: `url(${resolvedBackgroundImageUrl})`,
  }
})

const resolvedDescription = computed(
  () => props.description || props.event.description || 'Completa tus datos para registrarte.',
)
</script>

<template>
  <article :class="['hero-card', { 'hero-card--blend': !useOwnBackground }]" :style="heroStyle">
    <div class="hero-card__body">
      <p class="eyebrow eyebrow--light">{{ eyebrow }}</p>
      <h1 class="page-title">{{ event.name }}</h1>
      <p class="lead">{{ resolvedDescription }}</p>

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
    </div>
  </article>
</template>
