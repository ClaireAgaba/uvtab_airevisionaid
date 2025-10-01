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
