const API_URL = 'http://127.0.0.1:8000'

function formatError(data, status) {
  const detail = data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail) && detail.length) {
    return detail.map((e) => e.msg).join('; ')
  }
  return `Request failed (${status})`
}

export async function checkHealth() {
  const res = await fetch(`${API_URL}/api/health`)
  if (!res.ok) throw new Error(`Health check failed: ${res.status}`)
  return res.json()
}

export async function reviewCode(code) {
  let res
  try {
    res = await fetch(`${API_URL}/api/review`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code }),
    })
  } catch {
    throw new Error('Cannot reach the backend. Is it running?')
  }
  const data = await res.json().catch(() => null)
  if (!res.ok) throw new Error(formatError(data, res.status))
  return data
}
