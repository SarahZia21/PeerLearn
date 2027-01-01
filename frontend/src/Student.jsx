import { Stats, Badge, Stars, Empty } from './ui'
import { useState } from 'react'
import { api, act, useData, when, form, notify } from './api'
export default function Student() {
  const [query, setQuery] = useState('')
  const [picked, setPicked] = useState(null)
  const [subjects] = useData('/subjects')
  const [tutors, loadTutors] = useData('/tutors' + query)
  const [slots, loadSlots] = useData('/slots')
  const [mine, loadMine] = useData('/bookings/mine')
  const reload = () => { loadSlots(); loadMine(); loadTutors() }
  const search = e => {
    const d = form(e)
    setQuery('?' + new URLSearchParams(Object.entries(d).filter(([, v]) => v)))
    setPicked(null)
  }
  const count = s => mine.filter(b => b.status === s).length
  return <>
    <Stats items={[['Upcoming sessions', count('confirmed')], ['Waiting for tutor', count('pending')], ['Completed', count('completed')]]} />
    <h2>Find a tutor</h2>
    <form onSubmit={search} className="card">
      <select name="subject_id"><option value="">All subjects</option>{subjects.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}</select>
      <input name="semester" type="number" min="1" max="8" placeholder="Semester" />
      <input name="min_rating" type="number" min="0" max="5" placeholder="Min rating" />
      <button>Search</button>
    </form>
    {tutors.map(t => <div key={t.id} className="card">
      <div><b className="text-lg">{t.name}</b> <Stars value={t.rating} />
        <p>Semester {t.semester}. {t.bio}</p>
        <p className="mt-1 flex flex-wrap gap-1">{t.subjects.map(x => <span key={x.id} className="badge">{x.name}</span>)}</p></div>
      <button onClick={() => setPicked(t)}>View slots</button>
    </div>)}
    {picked && <><h2>Slots for {picked.name}</h2>
      {slots.filter(s => s.tutor_id === picked.id).map(s => <form key={s.id} className="card" onSubmit={e => {
        const d = form(e)
        act(async () => { await api.post('/bookings', { slot_id: s.id, subject_id: Number(d.subject) }); reload() })
      }}>
        <span>{when(s.start_time)} to {when(s.end_time)}</span>
        <select name="subject">{picked.subjects.map(x => <option key={x.id} value={x.id}>{x.name}</option>)}</select>
        <button>Book</button>
      </form>)}</>}
    {!tutors.length && <Empty>No tutors match. Try another subject or clear the filters.</Empty>}
    <h2>My bookings</h2>
    {!mine.length && <Empty>No bookings yet. Pick a tutor above and choose a time.</Empty>}
    {mine.map(b => <div key={b.id} className="card">
      <span>{b.subject} with {b.tutor}, {when(b.start_time)} <Badge status={b.status} /></span>
      {['pending', 'confirmed'].includes(b.status) && <button onClick={() => act(async () => {
        await api.patch(`/bookings/${b.id}/status`, { status: 'cancelled' }); reload() })}>Cancel</button>}
      {b.status === 'completed' && !b.reviewed && <form className="flex gap-2" onSubmit={e => {
        const d = form(e)
        act(async () => { await api.post('/reviews', { booking_id: b.id, rating: Number(d.rating), comment: d.comment }); reload(); notify('Review saved') })
      }}>
        <input name="rating" type="number" min="1" max="5" placeholder="1 to 5" required />
        <input name="comment" placeholder="Comment" /><button>Review</button>
      </form>}
    </div>)}
  </>
}
