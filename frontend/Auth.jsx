import { useState } from 'react'
import { api, act, form } from './api'
export default function Auth({ onLogin }) {
  const [isNew, setNew] = useState(false)
  const submit = e => {
    const d = form(e)
    act(async () => {
      if (isNew) await api.post('/auth/register', d)
      const r = await api.post('/auth/login', new URLSearchParams({ username: d.email, password: d.password }))
      sessionStorage.setItem('token', r.data.access_token)
      await onLogin()
    })
  }
  return <div className="mt-8 grid items-center gap-10 md:grid-cols-2">
  <section><h1 className="text-4xl font-extrabold leading-tight">Stuck on a subject? Book a senior who has passed it.</h1>
    <ul className="mt-5 grid gap-3 text-lg"><li><b>Find</b> approved tutors by subject, semester and rating.</li>
      <li><b>Book</b> a free time slot with no double bookings.</li><li><b>Review</b> your session to help other students choose.</li></ul></section>
  <form onSubmit={submit} className="grid gap-3 rounded-xl border border-slate-200 bg-white p-6">
    <h2 className="!mt-0">{isNew ? 'Create account' : 'Log in'}</h2>
    {isNew && <><input name="name" placeholder="Name" required minLength={2} />
      <select name="role"><option value="student">Student</option><option value="tutor">Tutor</option></select></>}
    <input name="email" type="email" placeholder="Email" required />
    <input name="password" type="password" placeholder="Password" required minLength={8} />
    <button>{isNew ? 'Register' : 'Log in'}</button>
    <a className="cursor-pointer underline" onClick={() => setNew(!isNew)}>{isNew ? 'I have an account' : 'Create an account'}</a>
  </form>
  </div>
}
