<script setup>
import { computed, reactive, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'

import { useAuthStore } from '../../stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const form = reactive({
  username: '',
  password: '',
})

const errorMessage = ref('')
const isSubmitting = computed(() => auth.state.loading)

async function handleSubmit() {
  errorMessage.value = ''

  try {
    await auth.login(form)

    const redirect =
      typeof route.query.redirect === 'string' && route.query.redirect.length > 0
        ? route.query.redirect
        : null

    await router.push(redirect || { name: 'admin-dashboard' })
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : 'No se pudo iniciar sesión.'
  }
}
</script>

<template>
  <main class="page-shell public-page">
    <section class="surface card-section login-card">
      <div>
        <p class="eyebrow">Acceso privado</p>
        <h1 class="page-title">Login del administrador</h1>
        <p class="muted">
          Ingresa con tu usuario y contraseña para administrar eventos, invitados y fondos.
        </p>
      </div>

      <form class="form-grid" @submit.prevent="handleSubmit">
        <div class="field field--full">
          <label for="username">Usuario</label>
          <input id="username" v-model="form.username" autocomplete="username" required />
        </div>

        <div class="field field--full">
          <label for="password">Contraseña</label>
          <input
            id="password"
            v-model="form.password"
            type="password"
            autocomplete="current-password"
            required
          />
        </div>

        <div v-if="errorMessage" class="field field--full">
          <div class="message message--error">{{ errorMessage }}</div>
        </div>

        <div class="field field--full actions-inline">
          <button class="button-primary" type="submit" :disabled="isSubmitting">
            {{ isSubmitting ? 'Ingresando...' : 'Entrar al panel' }}
          </button>
          <RouterLink class="button-secondary" :to="{ name: 'public-home' }">
            Volver al registro
          </RouterLink>
        </div>
      </form>
    </section>
  </main>
</template>

<style scoped>
.login-card {
  max-width: 520px;
  margin: 0 auto;
}
</style>
