export type Mode = 'answer' | 'discuss'

export interface AskResponse {
  answer: string
  citations: Array<{
    file: string
    page: number
    year?: string | null
    semester?: string | null
    chunk_id: string
    url?: string
  }>
}

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export async function ask(question: string, mode: Mode, use_web?: boolean): Promise<AskResponse> {
  const res = await fetch(`${API_BASE}/api/ask`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, mode, use_web }),
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(`API error ${res.status}: ${text}`)
  }
  return res.json()
}

export async function reindex(): Promise<{ indexed_chunks: number; dim: number }> {
  const res = await fetch(`${API_BASE}/api/reindex`, { method: 'POST' })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(`Reindex error ${res.status}: ${text}`)
  }
  return res.json()
}

export async function askStream(
  question: string,
  mode: Mode,
  use_web: boolean | undefined,
  onDelta: (delta: string) => void,
  onDone: (final: { citations: AskResponse['citations'] }) => void,
): Promise<void> {
  const res = await fetch(`${API_BASE}/api/ask_stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, mode, use_web }),
  })
  if (!res.ok || !res.body) {
    const text = await res.text().catch(() => '')
    throw new Error(`Stream error ${res.status}: ${text}`)
  }
  const reader = res.body.getReader()
  const dec = new TextDecoder()
  let buffer = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += dec.decode(value, { stream: true })
    const frames = buffer.split('\n\n')
    buffer = frames.pop() ?? ''
    for (const frame of frames) {
      const line = frame.split('\n').find(l => l.startsWith('data:'))
      if (!line) continue
      const jsonStr = line.slice(5).trim()
      if (!jsonStr) continue
      try {
        const obj = JSON.parse(jsonStr)
        if (obj.delta) onDelta(String(obj.delta))
        if (obj.done) onDone({ citations: obj.citations ?? [] })
      } catch {
        // ignore malformed chunk
      }
    }
  }
}
