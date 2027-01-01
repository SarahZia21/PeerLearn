import { api, act, useData, when, form, notify } from './api'
export default function Tutor() {
  const [subjects] = useData('/subjects')
  const [me, loadMe] = useData('/tutors/me')
  const [slots, loadSlots] = useData('/slots')
  const [mine, loadMine] = useData('/bookings/mine')
  const saveProfile = e => {
    const d = form(e)
    const ids = new FormData(e.target).getAll('subject').map(Number)
    act(async () => { await api.put('/tutors/me', { bio: d.bio, semester: Number(d.semester), subject_ids: ids }); notify('Profile saved'); loadMe() })
  }
  const addSlot = e => {
    const d = form(e)
    act(async () => { await api.post('/slots', { start_time: new Date(d.start).toISOString(), end_time: new Date(d.end).toISOString() }); loadSlots() })
  }
  return <>
    <h2>My profile</h2>
    <p className="mb-2">{me.approved ? 'Approved' : 'Waiting for admin approval'}, rating {me.rating?.toFixed(1)}</p>
    {me.id && <form onSubmit={saveProfile} className="card">
      <input name="bio" placeholder="Bio" defaultValue={me.bio} /><input name="semester" type="number" min="1" max="8" placeholder="Semester" defaultValue={me.semester} required />
      {subjects.map(s => <label key={s.id}><input type="checkbox" name="subject" value={s.id} defaultChecked={me.subjects.some(x => x.id === s.id)} /> {s.name}</label>)}
      <button>Save</button>
    </form>}
    <h2>My slots</h2>
    <form onSubmit={addSlot} className="card">
      <input name="start" type="datetime-local" required /><input name="end" type="datetime-local" required /><button>Add slot</button>
    </form>
    {slots.map(s => <div key={s.id} className="card"><span>{when(s.start_time)} to {when(s.end_time)}</span>
      <button onClick={() => act(async () => { await api.delete(`/slots/${s.id}`); loadSlots() })}>Delete</button></div>)}
    <h2>Booking requests and history</h2>
    {mine.map(b => <div key={b.id} className="card"><span>{b.subject} for {b.student}, {when(b.start_time)}: <b>{b.status}</b></span>
      {({ pending: ['confirmed', 'cancelled'], confirmed: ['completed', 'cancelled'] }[b.status] || []).map(status =>
        <button key={status} onClick={() => act(async () => { await api.patch(`/bookings/${b.id}/status`, { status }); loadMine() })}>
          {{ confirmed: 'Accept', completed: 'Mark completed', cancelled: 'Reject / cancel' }[status]}</button>)}
    </div>)}
    <h2>My reviews</h2>
    {me.reviews?.map(x => <div key={x.id} className="card">{x.rating}/5 {x.comment}</div>)}
  </>
}
