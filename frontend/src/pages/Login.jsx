import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'
import { Key, Loader2, ArrowRight } from 'lucide-react'
import { api, setToken } from '../lib/api'

export default function Login() {
  const [token, setTok] = useState('')
  const [loading, setLoading] = useState(false)
  const nav = useNavigate()

  async function submit(e) {
    e.preventDefault()
    if (!token.trim()) { toast.error('Enter a token'); return }
    setLoading(true)
    try {
      const r = await api.post('/api/v1/auth/login', { token: token.trim() })
      setToken(r.data.token)
      toast.success(`Welcome, ${r.data.user.token_name}`)
      nav('/dashboard')
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Invalid token')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen grid place-items-center grain px-4">
      <form onSubmit={submit} className="card w-full max-w-md p-8 relative z-10 fade-up">
        <div className="flex items-center gap-3 mb-8">
          <div className="w-10 h-10 rounded-md bg-acid grid place-items-center font-mono font-black text-ink-950">P</div>
          <div>
            <div className="font-mono font-bold tracking-tight">PIXELFORGE_AI</div>
            <div className="text-xs text-zinc-500">Admin authentication</div>
          </div>
        </div>
        <label className="text-xs uppercase tracking-wider font-mono text-zinc-500">Admin Token</label>
        <div className="relative mt-2">
          <Key className="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-500" size={16} />
          <input
            data-testid="login-token-input"
            type="password"
            autoFocus
            value={token}
            onChange={(e) => setTok(e.target.value)}
            placeholder="Paste your admin token"
            className="input mono pl-9"
          />
        </div>
        <button type="submit" disabled={loading} data-testid="login-submit-button"
                className="btn btn-primary w-full justify-center mt-6 disabled:opacity-50">
          {loading ? <Loader2 className="animate-spin" size={16} /> : <>Sign in <ArrowRight size={16}/></>}
        </button>
        <a href="/setup" className="block text-center text-xs text-zinc-500 mt-6 hover:text-acid">
          First time here? View setup guide
        </a>
      </form>
    </div>
  )
}
