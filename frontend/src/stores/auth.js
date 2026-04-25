import { reactive, readonly } from 'vue'

import { fetchCurrentAdmin, loginAdmin } from '../services/auth'
import { clearAccessToken, getAccessToken, setAccessToken } from '../services/auth-storage'

const state = reactive({
  token: getAccessToken(),
  admin: null,
  initialized: false,
  loading: false,
})

let bootstrapPromise = null

function clearSession() {
  clearAccessToken()
  state.token = null
  state.admin = null
  state.initialized = true
}

function persistToken(token) {
  setAccessToken(token)
  state.token = token
}

async function bootstrapAuth() {
  if (state.initialized) {
    return state.admin
  }

  if (!state.token) {
    state.initialized = true
    return null
  }

  if (bootstrapPromise) {
    return bootstrapPromise
  }

  state.loading = true

  bootstrapPromise = fetchCurrentAdmin()
    .then((admin) => {
      state.admin = admin
      state.initialized = true
      return admin
    })
    .catch(() => {
      clearSession()
      return null
    })
    .finally(() => {
      state.loading = false
      bootstrapPromise = null
    })

  return bootstrapPromise
}

async function login(credentials) {
  state.loading = true

  try {
    const payload = await loginAdmin(credentials)
    persistToken(payload.access_token)

    const admin = await fetchCurrentAdmin()
    state.admin = admin
    state.initialized = true

    return admin
  } catch (error) {
    clearSession()
    throw error
  } finally {
    state.loading = false
  }
}

function logout() {
  clearSession()
}

function isAuthenticated() {
  return Boolean(state.token && state.admin)
}

export function useAuthStore() {
  return {
    state: readonly(state),
    bootstrapAuth,
    login,
    logout,
    isAuthenticated,
  }
}
