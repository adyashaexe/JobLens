import { useEffect, useRef, useState } from 'react'

export default function Chat({ profile, onOpen }) {
  const [open, setOpen] = useState(false)
  const [msgs, setMsgs] = useState([{ role: 'assistant', text: 'Ask about the jobs, for example which role needs the least experience, or what to learn for backend roles.' }])
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const end = useRef()
  useEffect(() => { end.current?.scrollIntoView({ behavior: 'smooth' }) }, [msgs, open])

  async function send(e) {
    e.preventDefault()
    const q = text.trim()
    if (!q || busy) return
    const history = msgs.slice(1).map(m => ({ role: m.role, content: m.text }))
    setText(''); setBusy(true); setMsgs(m => [...m, { role: 'user', text: q }])
    try {
      const r = await fetch('/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question: q, history, profile }) })
      const d = await r.json()
      if (!r.ok) throw new Error()
      setMsgs(m => [...m, { role: 'assistant', text: d.answer, jobs: d.jobs }])
    } catch {
      setMsgs(m => [...m, { role: 'assistant', text: 'Could not reach the backend. Check that it is running on port 8000.' }])
    }
    setBusy(false)
  }

  return (
    <>
      <button className="fab btn" onClick={() => setOpen(o => !o)}>{open ? 'Close chat' : 'Ask JobLens'}</button>
      {open && (
        <section className="chat" aria-label="Chat with JobLens">
          <div className="msgs">
            {msgs.map((m, i) => (
              <div key={i} className={`msg ${m.role}`}>
                <p>{m.text}</p>
                {m.jobs && <div className="pills">{m.jobs.map(j => <button key={j.id} className="pill" onClick={() => onOpen(j)}>{j.title}, {j.company}</button>)}</div>}
              </div>
            ))}
            {busy && <div className="msg assistant"><p>Thinking...</p></div>}
            <div ref={end} />
          </div>
          <form onSubmit={send}>
            <input value={text} onChange={e => setText(e.target.value)} placeholder="Ask a question" aria-label="Your question" />
            <button className="btn">Send</button>
          </form>
        </section>
      )}
    </>
  )
}
