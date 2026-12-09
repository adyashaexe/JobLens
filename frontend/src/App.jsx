import { useEffect, useRef, useState } from 'react'
import Chat from './Chat.jsx'

const Ring = ({ v }) => (
  <div className="ring" style={{ '--v': v, '--c': v >= 80 ? 'var(--hi)' : v >= 60 ? 'var(--mid)' : 'var(--lo)' }}>
    <b>{v}%</b>
  </div>
)
const Chips = ({ items, kind }) => items.map(s => <span key={s} className={`chip ${kind || ''}`}>{s}</span>)

export default function App() {
  const [theme, setTheme] = useState(document.documentElement.dataset.theme)
  const [q, setQ] = useState('')
  const [f, setF] = useState({ location: '', type: '', min_salary: 0 })
  const [meta, setMeta] = useState({ locations: [], types: [] })
  const [jobs, setJobs] = useState([])
  const [file, setFile] = useState(null)
  const [open, setOpen] = useState(null)
  const [profile, setProfile] = useState(null)
  const [why, setWhy] = useState('')
  const [err, setErr] = useState('')
  const [loading, setLoading] = useState(true)
  const [drag, setDrag] = useState(false)
  const [onlySaved, setOnlySaved] = useState(false)
  const [saved, setSaved] = useState(() => JSON.parse(localStorage.getItem('jl-saved') || '[]'))
  const hero = useRef()

  useEffect(() => { document.documentElement.dataset.theme = theme; localStorage.setItem('jl-theme', theme) }, [theme])
  useEffect(() => { localStorage.setItem('jl-saved', JSON.stringify(saved)) }, [saved])
  useEffect(() => { fetch('/api/meta').then(r => r.json()).then(setMeta).catch(() => {}) }, [])
  useEffect(() => {
    const t = setTimeout(async () => {
      setLoading(true)
      try {
        const p = new URLSearchParams({ q, ...f })
        let r
        if (file) {
          const fd = new FormData(); fd.append('file', file)
          for (const [k, v] of p) fd.append(k, v)
          r = await fetch('/api/recommend', { method: 'POST', body: fd })
        } else r = await fetch('/api/jobs?' + p)
        const data = await r.json()
        if (!r.ok) throw new Error(data.detail || 'Request failed')
        setJobs(data.jobs); setProfile(data.profile || null); setErr('')
      } catch (e) {
        setErr(e.message && e.message !== 'Unexpected end of JSON input' && !/JSON/.test(e.message) ? e.message : 'Could not load jobs. Check that the backend is running on port 8000.')
        setJobs([])
      }
      setLoading(false)
    }, 250)
    return () => clearTimeout(t)
  }, [q, f, file])

  const lens = e => {
    const b = hero.current.getBoundingClientRect()
    hero.current.style.setProperty('--x', e.clientX - b.left + 'px')
    hero.current.style.setProperty('--y', e.clientY - b.top + 'px')
  }
  useEffect(() => { setWhy('') }, [open])
  const explain = async () => {
    setWhy('Thinking...')
    try {
      const r = await fetch('/api/explain', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ profile, job_id: open.id }) })
      setWhy((await r.json()).text)
    } catch { setWhy('Could not load the explanation.') }
  }
  const toggleSave = id => setSaved(s => (s.includes(id) ? s.filter(x => x !== id) : [...s, id]))
  const shown = onlySaved ? jobs.filter(j => saved.includes(j.id)) : jobs
  const pick = fl => fl && setFile(fl)
  const applyUrl = open?.url && /^https?:\/\//i.test(open.url)
    ? open.url
    : open
      ? `https://www.google.com/search?q=${encodeURIComponent(`${open.title} ${open.company} jobs`)}`
      : null

  return (
    <>
      <header className="bar">
        <div className="logo">
          <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round"><circle cx="10.5" cy="10.5" r="6.5" /><path d="M15.5 15.5 21 21" /></svg>
          JobLens
        </div>
        <button className="ghost" onClick={() => setTheme(t => (t === 'light' ? 'dark' : 'light'))} aria-label="Toggle theme">
          {theme === 'light' ? 'Dark mode' : 'Light mode'}
        </button>
      </header>

      <section className="hero" ref={hero} onMouseMove={lens}>
        <div className="glow" />
        <h1>See the jobs that fit you.</h1>
        <p>Search by meaning, filter by what matters, or drop your resume and let JobLens rank every role.</p>
        <input className="search" value={q} onChange={e => setQ(e.target.value)} placeholder="Try: python backend internship" aria-label="Search jobs" />
      </section>

      <main className="layout">
        <aside className="side">
          <div className={`drop ${drag ? 'on' : ''} ${file ? 'has' : ''}`}
            onDragOver={e => { e.preventDefault(); setDrag(true) }} onDragLeave={() => setDrag(false)}
            onDrop={e => { e.preventDefault(); setDrag(false); pick(e.dataTransfer.files[0]) }}>
            {file ? (
              <>
                <b>{file.name}</b><span>Ranking jobs against your resume</span>
                <button className="ghost" onClick={() => setFile(null)}>Remove resume</button>
              </>
            ) : (
              <>
                <b>Match with your resume</b><span>Drop a PDF or TXT here</span>
                <label className="btn">Choose file<input type="file" accept=".pdf,.txt" hidden onChange={e => pick(e.target.files[0])} /></label>
              </>
            )}
          </div>

          {profile && (
            <div className="profile">
              <h3>Found in your resume</h3>
              <div className="chips"><Chips items={profile.skills.slice(0, 16)} kind="ok" /></div>
              <p className="muted">{profile.years_experience} years of experience. {profile.summary}</p>
            </div>
          )}
          <h3>Location</h3>
          <div className="pills">
            {['', ...meta.locations].map(l => <button key={l} className={`pill ${f.location === l ? 'act' : ''}`} onClick={() => setF({ ...f, location: l })}>{l || 'Anywhere'}</button>)}
          </div>
          <h3>Job type</h3>
          <div className="pills">
            {['', ...meta.types].map(t => <button key={t} className={`pill ${f.type === t ? 'act' : ''}`} onClick={() => setF({ ...f, type: t })}>{t || 'All types'}</button>)}
          </div>
          <h3>Pays up to at least <em>{f.min_salary ? f.min_salary + ' LPA' : 'any'}</em></h3>
          <input type="range" min="0" max="30" step="2" value={f.min_salary} onChange={e => setF({ ...f, min_salary: +e.target.value })} />
          <label className="check"><input type="checkbox" checked={onlySaved} onChange={e => setOnlySaved(e.target.checked)} /> Saved jobs only ({saved.length})</label>
        </aside>

        <section className="list" aria-busy={loading}>
          <div className="count">{loading ? 'Searching...' : `${shown.length} ${shown.length === 1 ? 'job' : 'jobs'}${file ? ' ranked by resume match' : ''}`}</div>
          {err && <div className="note err">{err}</div>}
          {!err && !loading && !shown.length && <div className="note">No jobs match. Loosen a filter or try different words.</div>}
          {shown.map(j => (
            <article key={j.id} className="job" tabIndex={0} onClick={() => setOpen(j)} onKeyDown={e => e.key === 'Enter' && setOpen(j)}>
              <div className="main">
                <h2>{j.title}</h2>
                <div className="meta">{j.company} in {j.location}, {j.type}, {j.salary_min} to {j.salary_max} LPA, {j.posted}</div>
                <div className="chips"><Chips items={j.skills} kind={file ? undefined : ''} /></div>
              </div>
              {j.score != null && <Ring v={j.score} />}
            </article>
          ))}
        </section>
      </main>

      <Chat profile={profile} onOpen={setOpen} />
      <div className={`scrim ${open ? 'on' : ''}`} onClick={() => setOpen(null)} />
      <aside className={`drawer ${open ? 'on' : ''}`} aria-hidden={!open}>
        {open && (
          <>
            <button className="ghost x" onClick={() => setOpen(null)}>Close</button>
            <h2>{open.title}</h2>
            <div className="meta">{open.company} in {open.location}, {open.type}, {open.exp}+ years</div>
            {open.score != null && <div className="gauge"><Ring v={open.score} /><span>Resume match</span></div>}
            <p>{open.desc}</p>
            {profile && open.score != null && (
              <div className="why"><button className="ghost" onClick={explain}>Why this fits</button>{why && <p className="muted">{why}</p>}</div>
            )}
            {open.score != null ? (
              <>
                <h3>Skills you have</h3><div className="chips">{open.matched.length ? <Chips items={open.matched} kind="ok" /> : <span className="muted">None found yet</span>}</div>
                <h3>Skills to learn</h3><div className="chips">{open.missing.length ? <Chips items={open.missing} kind="miss" /> : <span className="muted">You cover everything</span>}</div>
              </>
            ) : (
              <><h3>Skills</h3><div className="chips"><Chips items={open.skills} /></div></>
            )}
            <div className="row">
              <button className="btn" onClick={() => toggleSave(open.id)}>{saved.includes(open.id) ? 'Saved' : 'Save job'}</button>
              <a className="ghost apply-link" href={applyUrl} target="_blank" rel="noopener noreferrer">
                {open.url && /^https?:\/\//i.test(open.url) ? 'Apply' : 'Find application'}
              </a>
            </div>
          </>
        )}
      </aside>
    </>
  )
}
