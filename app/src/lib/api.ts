const TOKEN_KEY = 'nextgen-career.auth-token'
const USER_ID_KEY = 'nextgen-career.auth-user-id'

export function getAuthToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setAuthToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token)
}

export function getAuthUserId(): string | null {
  return localStorage.getItem(USER_ID_KEY)
}

export function setAuthUserId(userId: string): void {
  localStorage.setItem(USER_ID_KEY, userId)
}

export function setAuthSession(token: string, userId: string): void {
  try {
    setAuthToken(token)
    setAuthUserId(userId)
  } catch (error) {
    clearAuthToken()
    throw error
  }
}

export function clearAuthToken(): void {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(USER_ID_KEY)
}

export function apiFetch(input: RequestInfo | URL, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers)
  const token = getAuthToken()
  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }
  return fetch(input, { ...init, headers }).then((response) => {
    if (response.status === 401 && token) {
      clearAuthToken()
      window.dispatchEvent(new Event('career:auth-expired'))
    }
    return response
  })
}
