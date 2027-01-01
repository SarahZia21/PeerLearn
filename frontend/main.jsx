import { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { api, act, form, notify } from './api'
import Auth from './Auth'
import Student from './Student'
import Tutor from './Tutor'
import Admin from './Admin'
import './index.css'

function App() {
  const [user, setUser] = useState(null)
  const [ready, setReady] = useState(false)
  const load = () => api.get('/users/me').then(r => setUser(r.data))
    .catch(() => sessionStorage.removeItem('token')).finally(() => setReady(true))
  useEffect(() => { load() }, [])
  const [note, setNote] = useState('')
  useEffect(() => {
    const show = e => setNote(e.detail)
    window.addEventListener('notify', show)
    return () => window.removeEventListener('notify', show)
  }, [])
  if (!ready) return <p className="p-4">Loading... (the free server can take a minute to wake)</p>
  const guard = (role, page) => user?.role === role ? page : <Navigate to="/" />
  return <BrowserRouter>
    <header className="flex flex-wrap items-center gap-3 border-b border-slate-200 bg-white px-4 py-3">
      <div className="mr-auto"><b className="brand text-2xl">PeerLearn</b></div>
      {user && <><form className="flex gap-2" onSubmit={e => { const d = form(e); act(async () => { await api.put('/users/me', d); await load(); notify('Name updated') }) }}>
        <input name="name" defaultValue={user.name} aria-label="Your name" className="w-36" /><button>Save</button></form>
        <span className="badge">{user.role}</span>
        <button onClick={() => { sessionStorage.clear(); location.assign('/') }}>Log out</button></>}
    </header>
    <main className="mx-auto max-w-4xl p-4 pb-16">
    {note && <p role="status" className="card justify-between border-l-4 border-amber-400">{note}<button onClick={() => setNote('')}>Close</button></p>}<Routes>
      <Route path="/" element={user ? <Navigate to={'/' + user.role} /> : <Auth onLogin={load} />} />
      <Route path="/student" element={guard('student', <Student />)} />
      <Route path="/tutor" element={guard('tutor', <Tutor />)} />
      <Route path="/admin" element={guard('admin', <Admin />)} />
      <Route path="*" element={<Navigate to="/" />} />
    </Routes></main>
  </BrowserRouter>
}
createRoot(document.getElementById('root')).render(<App />)
