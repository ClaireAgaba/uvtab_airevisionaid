import React, { useMemo, useState } from 'react'
import { ask, askStream, reindex, type AskResponse, type Mode } from './api'

type ChatMessage = {
  role: 'user' | 'assistant'
  content: string
  citations?: AskResponse['citations']
}

const MODE_OPTIONS: Mode[] = ['answer', 'discuss']

export default function App() {
  const [mode, setMode] = useState<Mode>('answer')
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [useWeb, setUseWeb] = useState<boolean>(() => {
    const envDefault = (import.meta as any).env.VITE_USE_WEB
    return String(envDefault).toLowerCase() === 'true'
  })
  const apiBase = useMemo(() => (import.meta as any).env.VITE_API_BASE || 'http://localhost:8000', [])

  async function onAsk(e?: React.FormEvent) {
    e?.preventDefault()
    const q = question.trim()
    if (!q) return
    setMessages((prev) => [...prev, { role: 'user', content: q }])
    setQuestion('')
    setLoading(true)
    // Start a streaming assistant message
    const idx = messages.length + 1
    setMessages((prev) => [...prev, { role: 'assistant', content: '' }])
    let acc = ''
    try {
      await askStream(q, mode, useWeb, (delta) => {
        acc += delta
        setMessages((prev) => prev.map((m, i) => i === idx ? { ...m, content: acc } : m))
      }, (final) => {
        setMessages((prev) => prev.map((m, i) => i === idx ? { ...m, citations: final.citations } : m))
      })
    } catch (streamErr: any) {
      // Fallback to non-streaming
      try {
        const res = await ask(q, mode, useWeb)
        setMessages((prev) => prev.map((m, i) => i === idx ? { ...m, content: res.answer, citations: res.citations } : m))
      } catch (err: any) {
        setMessages((prev) => prev.map((m, i) => i === idx ? { ...m, content: `Error: ${err?.message || String(err)}` } : m))
      }
    } finally {
      setLoading(false)
    }
  }

  async function onReindex() {
    setLoading(true)
    try {
      const result = await reindex()
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: `Reindexed ${result.indexed_chunks} chunks (dim ${result.dim}).` },
      ])
    } catch (err: any) {
      setMessages((prev) => [...prev, { role: 'assistant', content: `Reindex failed: ${err?.message || String(err)}` }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={styles.page}>
      <header style={styles.header}>
        <div style={{display:'flex', alignItems:'center', gap:10}}>
          <div style={styles.logo}>UV</div>
          <div>
            <h1 style={{ margin: 0, fontSize: 18, letterSpacing: 0.2 }}>UVTAB AI Revision Assistant</h1>
            <div style={{ opacity: 0.7, fontSize: 12 }}>Backend: {apiBase}</div>
          </div>
        </div>
        <div style={styles.controls}>
          <label style={styles.label}>
            Mode
            <select value={mode} onChange={(e) => setMode(e.target.value as Mode)} style={styles.select}>
              {MODE_OPTIONS.map((m) => (
                <option key={m} value={m}>{m}</option>
              ))}
            </select>
          </label>
          <label style={styles.toggleLabel}>
            <input type="checkbox" checked={useWeb} onChange={(e) => setUseWeb(e.target.checked)} />
            <span>Use Web</span>
          </label>
          <button onClick={onReindex} disabled={loading} style={styles.ghostBtn}>Reindex</button>
        </div>
      </header>

      <main style={styles.main}>
        <div style={styles.chatBox}>
          {messages.length === 0 && (
            <div style={styles.placeholder}>
              <div style={{fontWeight:600, marginBottom:6}}>Welcome!</div>
              This is a platform to help candidates with their personal revision or group discussions. Ask about any topic and we will discuss it together.
            </div>
          )}
          {messages.map((m, i) => (
            <div key={i} style={m.role === 'user' ? styles.userMsg : styles.assistantMsg}>
              <div style={styles.msgHeader}>
                <span style={styles.rolePill}>{m.role === 'user' ? 'USER' : 'ASSISTANT'}</span>
              </div>
              <div style={styles.msgContent}>{m.content}</div>
              {m.citations && m.citations.length > 0 && (
                <details style={styles.citations}>
                  <summary style={{cursor:'pointer'}}>Sources</summary>
                  <ul style={{ margin: '6px 0 0 18px' }}>
                    {m.citations.map((c, idx) => {
                      const hasUrl = (c as any).url
                      return (
                        <li key={idx}>
                          {hasUrl ? (
                            <a href={(c as any).url} target="_blank" rel="noreferrer">{c.file}</a>
                          ) : (
                            <span>{c.file}</span>
                          )}
                          {c.page ? <span> p.{c.page}</span> : null}
                        </li>
                      )
                    })}
                  </ul>
                </details>
              )}
            </div>
          ))}
        </div>
      </main>

      <form onSubmit={onAsk} style={styles.footer}>
        <input
          type="text"
          placeholder={loading ? 'Working...' : 'Type your question and press Enter'}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          style={styles.input}
          disabled={loading}
        />
        <button type="submit" disabled={loading || !question.trim()} style={styles.primaryBtn}>Ask</button>
      </form>
    </div>
  )
}

const styles: Record<string, React.CSSProperties> = {
  page: { display: 'grid', gridTemplateRows: 'auto 1fr auto', minHeight: '100dvh' },
  header: {
    display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 12,
    padding: '12px 16px', borderBottom: '1px solid #27304a', background: 'rgba(8,12,24,0.55)',
    backdropFilter: 'blur(6px)'
  },
  logo: {
    width: 28, height: 28, borderRadius: 6, background: 'linear-gradient(135deg,#6aa2ff,#9b7bff)',
    display:'grid', placeItems:'center', fontWeight:700
  },
  controls: { display: 'flex', alignItems: 'center', gap: 8 },
  label: { display: 'flex', alignItems: 'center', gap: 6, fontSize: 14, background:'#151b2c', padding:'6px 8px', borderRadius:8, border:'1px solid #27304a' },
  toggleLabel: { display: 'flex', alignItems: 'center', gap: 6, fontSize: 14, background:'#151b2c', padding:'6px 8px', borderRadius:8, border:'1px solid #27304a' },
  select: { padding: '6px 8px' },
  ghostBtn: { padding: '8px 12px', cursor: 'pointer', background:'transparent', color:'#d3d9e7', border:'1px solid #3a486b', borderRadius:8 },
  primaryBtn: { padding: '10px 14px', fontSize: 16, cursor: 'pointer', background:'linear-gradient(135deg,#6aa2ff,#9b7bff)', border:'none', borderRadius:8, color:'#0b1020', fontWeight:700 },
  main: { padding: 16 },
  chatBox: { maxWidth: 960, margin: '0 auto', display: 'grid', gap: 12 },
  placeholder: { opacity: 0.9, background:'#0f162c', border:'1px dashed #2c3757', padding:16, borderRadius:10 },
  userMsg: { background: 'linear-gradient(180deg,#15213d,#111a32)', padding: 14, borderRadius: 12, border:'1px solid #253153' },
  assistantMsg: { background: 'linear-gradient(180deg,#131f3a,#10182c)', padding: 14, borderRadius: 12, border:'1px solid #22304f' },
  msgHeader: { display:'flex', justifyContent:'space-between', marginBottom: 6 },
  rolePill: { fontSize: 11, letterSpacing: 0.4, padding: '2px 6px', borderRadius: 999, background:'#213055', color:'#c9d3ec' },
  msgContent: { whiteSpace: 'pre-wrap', lineHeight: 1.5 },
  citations: { marginTop: 8, fontSize: 13, opacity: 0.95, background:'#0f162c', border:'1px solid #22304f', borderRadius:8, padding:8 },
  footer: { display: 'flex', gap: 8, padding: 12, borderTop: '1px solid #27304a', background:'rgba(8,12,24,0.6)', backdropFilter:'blur(6px)' },
  input: { flex: 1, padding: '12px 14px', fontSize: 16, borderRadius: 10, border: '1px solid #2c3757', background:'#0f162c', color:'#e9ecf1' }
}
