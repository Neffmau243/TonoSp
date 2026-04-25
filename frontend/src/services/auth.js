import { apiClient } from './http'

export async function loginAdmin({ username, password }) {
  const form = new URLSearchParams()
  form.set('username', username.trim())
  form.set('password', password)

  const { data } = await apiClient.post('/auth/login', form, {
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
  })

  return data
}

export async function fetchCurrentAdmin() {
  const { data } = await apiClient.get('/auth/me')
  return data
}
