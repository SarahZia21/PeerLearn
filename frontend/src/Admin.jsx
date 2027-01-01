import { Stats, Empty } from './ui'
import { api, act, useData, form } from './api'
export default function Admin() {
  const [stats, loadStats] = useData('/admin/stats')
  const [tutors, loadTutors] = useData('/admin/tutors')
  const [users, loadUsers] = useData('/admin/users')
  const [subjects, loadSubjects] = useData('/subjects')
  const run = (fn, load) => act(async () => { await fn(); load(); loadStats() })
  return <>
    <h2>Dashboard</h2>
    <Stats items={[['Users', stats.users], ['Bookings', stats.bookings_per_subject?.reduce((n, x) => n + x.count, 0)], ['Tutors to approve', tutors.filter(t => !t.approved).length], ['Subjects', subjects.length]]} />
    <h2>Bookings per subject</h2>
    {!stats.bookings_per_subject?.length && <Empty>The chart fills in after the first booking.</Empty>}
    {stats.bookings_per_subject?.map(x => <div key={x.subject} className="mb-2"><p>{x.subject}: {x.count}</p>
      <div className="h-3 rounded bg-teal-700" style={{ width: 100 * x.count / Math.max(...stats.bookings_per_subject.map(y => y.count)) + '%' }} /></div>)}
    <p className="mt-4">Top tutors: {stats.top_tutors?.map(t => `${t.name} (${t.rating.toFixed(1)})`).join(', ') || 'none yet'}</p>
    <h2>Tutors</h2>
    {tutors.map(t => <div key={t.id} className="card"><span>{t.name}, semester {t.semester}</span>
      <button onClick={() => run(() => api.patch(`/admin/tutors/${t.id}/approve?approved=${!t.approved}`), loadTutors)}>{t.approved ? 'Revoke' : 'Approve'}</button></div>)}
    <h2>Subjects</h2>
    <form className="card" onSubmit={e => { const d = form(e); run(() => api.post('/subjects', d), loadSubjects); e.target.reset() }}>
      <input name="code" placeholder="Code" required /><input name="name" placeholder="Name" required /><button>Add</button></form>
    {subjects.map(s => <form key={s.id} className="card" onSubmit={e => { const d = form(e); run(() => api.put(`/subjects/${s.id}`, d), loadSubjects) }}>
      <input name="code" defaultValue={s.code} /><input name="name" defaultValue={s.name} /><button>Update</button>
      <button type="button" onClick={() => run(() => api.delete(`/subjects/${s.id}`), loadSubjects)}>Delete</button></form>)}
    <h2>Users</h2>
    {users.map(u => <div key={u.id} className="card"><span>{u.name} ({u.email}, {u.role})</span>
      <button onClick={() => run(() => api.patch(`/admin/users/${u.id}/active?active=${!u.active}`), loadUsers)}>{u.active ? 'Deactivate' : 'Activate'}</button></div>)}
  </>
}
