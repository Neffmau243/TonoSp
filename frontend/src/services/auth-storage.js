const ACCESS_TOKEN_KEY = 'chris.admin.access_token'

function getStorage() {
  if (typeof window === 'undefined') {
    return null
  }

  return window.localStorage
}

export function getAccessToken() {
  return getStorage()?.getItem(ACCESS_TOKEN_KEY) || null
}

export function setAccessToken(token) {
  getStorage()?.setItem(ACCESS_TOKEN_KEY, token)
}

export function clearAccessToken() {
  getStorage()?.removeItem(ACCESS_TOKEN_KEY)
}
