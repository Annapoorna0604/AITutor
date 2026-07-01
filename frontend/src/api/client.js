const BASE = '/api'

// ── Token store (in-memory; refreshed via cookie) ─────────────

let _accessToken = null

export function setAccessToken(token) { _accessToken = token }
export function getAccessToken() { return _accessToken }
export function clearAccessToken() { _accessToken = null }

// ── Base fetch ────────────────────────────────────────────────

async function apiFetch(path, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) }
  if (_accessToken) headers['Authorization'] = `Bearer ${_accessToken}`

  const res = await fetch(`${BASE}${path}`, { ...options, headers, credentials: 'include' })

  // Auto-refresh on 401
  if (res.status === 401 && path !== '/auth/refresh' && path !== '/auth/login') {
    const refreshed = await refreshToken()
    if (refreshed) {
      headers['Authorization'] = `Bearer ${_accessToken}`
      return fetch(`${BASE}${path}`, { ...options, headers, credentials: 'include' })
    }
  }
  return res
}

// ── Auth ─────────────────────────────────────────────────────

export async function register(data) {
  const res = await apiFetch('/auth/register', { method: 'POST', body: JSON.stringify(data) })
  if (!res.ok) throw await res.json()
  const json = await res.json()
  setAccessToken(json.access_token)
  return json
}

export async function login(username_or_email, password) {
  const res = await apiFetch('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ username_or_email, password }),
  })
  if (!res.ok) throw await res.json()
  const json = await res.json()
  setAccessToken(json.access_token)
  return json
}

export async function refreshToken() {
  try {
    const res = await fetch(`${BASE}/auth/refresh`, { method: 'POST', credentials: 'include' })
    if (!res.ok) return false
    const json = await res.json()
    setAccessToken(json.access_token)
    return true
  } catch { return false }
}

export async function logout() {
  await apiFetch('/auth/logout', { method: 'POST' })
  clearAccessToken()
}

export async function getMe() {
  const res = await apiFetch('/auth/me')
  if (!res.ok) throw await res.json()
  return res.json()
}

// ── Session ───────────────────────────────────────────────────

export async function createSession(data) {
  const res = await apiFetch('/session', { method: 'POST', body: JSON.stringify(data) })
  if (!res.ok) throw await res.json()
  return res.json()
}

export async function getSessions() {
  const res = await apiFetch('/session')
  if (!res.ok) throw await res.json()
  return res.json()
}

export async function getSessionMessages(sessionId) {
  const res = await apiFetch(`/session/${sessionId}/messages`)
  if (!res.ok) throw await res.json()
  return res.json()
}

// ── Image Upload ──────────────────────────────────────────────

export async function uploadImage(sessionId, file) {
  const formData = new FormData()
  formData.append('session_id', sessionId)
  formData.append('file', file)

  const headers = {}
  if (_accessToken) headers['Authorization'] = `Bearer ${_accessToken}`

  const res = await fetch(`${BASE}/upload`, {
    method: 'POST',
    headers,
    body: formData,
    credentials: 'include',
  })
  if (!res.ok) throw await res.json()
  return res.json()
}

// ── Chat (SSE streaming) ──────────────────────────────────────

export function streamChat({ sessionId, message, subject, imageId, mode, onToken, onDone, onError }) {
  const headers = { 'Content-Type': 'application/json' }
  if (_accessToken) headers['Authorization'] = `Bearer ${_accessToken}`

  const controller = new AbortController()

  fetch(`${BASE}/chat`, {
    method: 'POST',
    headers,
    credentials: 'include',
    signal: controller.signal,
    body: JSON.stringify({
      session_id: sessionId,
      message,
      subject,
      image_id: imageId || null,
      mode: mode || 'chat',
    }),
  }).then(async res => {
    if (!res.ok) {
      const err = await res.json()
      onError?.(err.detail || 'Chat failed')
      return
    }
    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() // keep incomplete line

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue
        const data = line.slice(6)
        if (data === '[DONE]') { onDone?.(); return }
        if (data.startsWith('[ERROR]')) { onError?.(data.slice(7)); return }
        // Unescape newlines we escaped on the server
        onToken?.(data.replace(/\\n/g, '\n'))
      }
    }
    onDone?.()
  }).catch(err => {
    if (err.name !== 'AbortError') onError?.(err.message)
  })

  return () => controller.abort()  // return cancel function
}

// ── Practice ──────────────────────────────────────────────────

export async function generatePractice(data) {
  const res = await apiFetch('/practice', { method: 'POST', body: JSON.stringify(data) })
  if (!res.ok) throw await res.json()
  return res.json()
}

// ── Progress ──────────────────────────────────────────────────

export async function getProgress() {
  const res = await apiFetch('/progress')
  if (!res.ok) throw await res.json()
  return res.json()
}

export async function submitAttempt(data) {
  const res = await apiFetch('/progress/attempt', { method: 'POST', body: JSON.stringify(data) })
  if (!res.ok) throw await res.json()
  return res.json()
}
