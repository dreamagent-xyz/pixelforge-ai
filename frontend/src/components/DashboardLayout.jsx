import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { LayoutDashboard, Sparkles, Layers, History, Settings, Activity, BarChart3, LogOut, Cpu } from 'lucide-react'
import { useEffect, useState } from 'react'
import { api, clearToken } from '../lib/api'
import { toast } from 'sonner'

const nav = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Overview', end: true, id: 'nav-overview' },
  { to: '/dashboard/enhancer', icon: Sparkles, label: 'Enhancer', id: 'nav-enhancer' },
  { to: '/dashboard/batch', icon: Layers, label: 'Batch', id: 'nav-batch' },
  { to: '/dashboard/history', icon: History, label: 'History', id: 'nav-history' },
  { to: '/dashboard/analytics', icon: BarChart3, label: 'Analytics', id: 'nav-analytics' },
  { to: '/dashboard/status', icon: Activity, label: 'Status', id: 'nav-status' },
  { to: '/dashboard/admin', icon: Settings, label: 'Admin', id: 'nav-admin' },
]

export default function DashboardLayout() {
  const navg = useNavigate()
  const [info, setInfo] = useState(null)
  useEffect(() => {
    api.get('/api/v1/info').then(r => setInfo(r.data)).catch(() => {})
  }, [])
  async function logout() {
    try { await api.post('/api/v1/auth/logout') } catch {}
    clearToken(); toast.success('Signed out'); navg('/login')
  }
  return (
    <div className="min-h-screen flex">
      <aside className="w-64 border-r border-ink-700 bg-ink-900 flex flex-col">
        <div className="p-5 border-b border-ink-700 flex items-center gap-3">
          <div className="w-9 h-9 rounded-md bg-acid grid place-items-center font-mono font-black text-ink-950">P</div>
          <div>
            <div className="font-mono font-bold text-sm tracking-tight">PIXELFORGE_AI</div>
            <div className="text-[10px] text-zinc-500 font-mono uppercase">v{info?.version || '1.0.0'}</div>
          </div>
        </div>
        <nav className="flex-1 p-3 space-y-1">
          {nav.map(({ to, icon: Icon, label, end, id }) => (
            <NavLink
              key={to} to={to} end={end} data-testid={id}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive ? 'bg-acid/10 text-acid border border-acid/20' : 'text-zinc-400 hover:text-white hover:bg-ink-800'
                }`}>
              <Icon size={16} /> {label}
            </NavLink>
          ))}
        </nav>
        <div className="p-3 border-t border-ink-700">
          {info && (
            <div className="px-3 py-2 mb-2 bg-ink-800 rounded-lg text-[11px] font-mono">
              <div className="flex items-center gap-2 text-zinc-500"><Cpu size={11}/> TIER</div>
              <div className={`mt-1 font-bold ${info.tier === 'high' ? 'text-acid' : info.tier === 'mid' ? 'text-amber' : 'text-zinc-300'}`}>
                {info.tier.toUpperCase()}
              </div>
              <div className="text-[10px] text-zinc-500 mt-1">{info.cpu_count} CPU • {info.ram_gb}GB RAM {info.has_gpu ? '• GPU' : ''}</div>
            </div>
          )}
          <button onClick={logout} className="btn btn-ghost w-full justify-center" data-testid="logout-btn">
            <LogOut size={14} /> Sign out
          </button>
        </div>
      </aside>
      <main className="flex-1 overflow-auto">
        <Outlet />
      </main>
    </div>
  )
}
