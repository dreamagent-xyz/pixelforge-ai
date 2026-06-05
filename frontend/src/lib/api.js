import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || ''

export const api = axios.create({ baseURL: API_BASE })

api.interceptors.request.use((config) => {
  const t = localStorage.getItem('pf_token')
  if (t) config.headers.Authorization = `Bearer ${t}`
  return config
})

api.interceptors.response.use(
  (r) => r,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('pf_token')
      if (!window.location.pathname.startsWith('/login')) {
        window.location.href = '/login'
      }
    }
    return Promise.reject(err)
  }
)

export function getToken() { return localStorage.getItem('pf_token') }
export function setToken(t) { localStorage.setItem('pf_token', t) }
export function clearToken() { localStorage.removeItem('pf_token') }

export function imageUrl(relPath) {
  if (!relPath) return ''
  const t = getToken()
  return `${API_BASE}/api/v1/images/file/${relPath}?token=${encodeURIComponent(t)}`
}
