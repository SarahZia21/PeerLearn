import axios from 'axios'
import { useEffect, useState, useCallback } from 'react'
export const api = axios.create({ baseURL: (import.meta.env.VITE_API_URL || 'http://localhost:8000') + '/api' })
api.interceptors.request.use(c => {
  const t = sessionStorage.getItem('token')
  if (t) c.headers.Authorization = `Bearer ${t}`
  return c
})
export const notify = text => window.dispatchEvent(new CustomEvent('notify', { detail: text }))
export async function act(fn) {
  try { await fn() } catch (e) {
    const d = e.response?.data?.detail
    notify(typeof d === 'string' ? d : d?.[0]?.msg || 'Request failed')
  }
}
export function useData(url) {
  const [data, set] = useState([])
  const load = useCallback(() => act(async () => set((await api.get(url)).data)), [url])
  useEffect(() => { load() }, [load])
  return [data, load]
}
export const when = d => new Date(d).toLocaleString()
export const form = e => { e.preventDefault(); return Object.fromEntries(new FormData(e.target)) }
