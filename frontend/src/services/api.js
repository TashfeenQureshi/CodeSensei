const API_URL = 'http://127.0.0.1:8000'

function formatError(data, status) {
  const detail = data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail) && detail.length) {
    return detail.map((e) => e.msg).join('; ')
  }
  return `Request failed (${status})`
}

async function request(path, options) {
  let res
  try {
    res = await fetch(`${API_URL}${path}`, options)
  } catch {
    throw new Error('Cannot reach the backend. Is it running?')
  }
  const data = await res.json().catch(() => null)
  if (!res.ok) throw new Error(formatError(data, res.status))
  return data
}

function postJson(path, body) {
  return request(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
}

export async function checkHealth() {
  const res = await fetch(`${API_URL}/api/health`)
  if (!res.ok) throw new Error(`Health check failed: ${res.status}`)
  return res.json()
}

export function reviewCode(code, source) {
  return postJson('/api/review', { code, source })
}

export function generateTests(code) {
  return postJson('/api/tests/generate', { code })
}

export function listRepoFiles(url) {
  return postJson('/api/github/files', { url })
}

export function getRepoFile(url, path, branch) {
  return postJson('/api/github/file', { url, path, branch })
}

export function listReviews() {
  return request('/api/reviews')
}

export function getReview(id) {
  return request(`/api/reviews/${id}`)
}

export function compareReviews(before, after) {
  return request(`/api/reviews/compare?a=${before}&b=${after}`)
}
