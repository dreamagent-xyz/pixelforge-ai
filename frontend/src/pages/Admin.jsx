import { useEffect, useState } from 'react'
import { api } from '../lib/api'
import { Plus, Copy, Trash2, AlertCircle, HardDrive, Sparkles } from 'lucide-react'
import { toast } from 'sonner'

export default function Admin() {
  const [tokens, setTokens] = useState([])
  const [logs, setLogs] = useState([])
  const [alerts, setAlerts] = useState([])
  const [storage, setStorage] = useState(null)
  const [config, setConfig] = useState(null)
  const [newName, setNewName] = useState('api-token')

  async function loadAll() {
    const [t, l, a, s, c] = await Promise.all([
      api.get('/api/v1/admin/tokens'),
      api.get('/api/v1/admin/logs?limit=20'),
      api.get('/api/v1/admin/alerts'),
      api.get('/api/v1/admin/storage'),
      api.get('/api/v1/admin/config'),
    ])
    setTokens(t.data.items); setLogs(l.data.items); setAlerts(a.data.items)
    setStorage(s.data); setConfig(c.data)
  }
  useEffect(() => { loadAll() }, [])

  async function createToken() {
    const r = await api.post('/api/v1/admin/tokens', { name: newName })
    toast.success('Token created')
    navigator.clipboard?.writeText(r.data.token)
    loadAll()
  }
  async function revoke(name) {
    await api.delete(`/api/v1/admin/tokens/${name}`)
    toast.success('Revoked'); loadAll()
  }
  async function cleanup() {
    const r = await api.post('/api/v1/admin/cleanup')
    toast.success(`Removed ${r.data.removed} temp files`); loadAll()
  }
  function fmtBytes(b) {
    if (!b) return '0 B'
    const u = ['B','KB','MB','GB','TB']; let i = 0; let n = b
    while (n >= 1024 && i < u.length - 1) { n /= 1024; i++ }
    return `${n.toFixed(1)} ${u[i]}`
  }

  return (
    <div className="p-8 max-w-7xl">
      <h1 className="text-4xl font-bold mb-1">Admin</h1>
      <p className="text-zinc-400 mb-8 text-sm">Tokens, alerts, storage, system config.</p>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <div className="font-bold mb-4 flex items-center gap-2"><Sparkles size={16}/> API Tokens</div>
          <div className="flex gap-2 mb-4">
            <input className="input" value={newName} onChange={e => setNewName(e.target.value)} placeholder="Token name" data-testid="token-name-input"/>
            <button onClick={createToken} className="btn btn-primary" data-testid="create-token-btn"><Plus size={14}/> Create</button>
          </div>
          <table className="data">
            <thead><tr><th>Name</th><th>Token</th><th>Last used</th><th></th></tr></thead>
            <tbody>
              {tokens.map(t => (
                <tr key={t.name + (t.token_masked || '')}>
                  <td>{t.name}</td>
                  <td className="font-mono text-xs">{t.token_masked}</td>
                  <td className="font-mono text-xs text-zinc-500">{t.last_used?.slice(0,16) || '—'}</td>
                  <td>
                    {!t.revoked && t.name !== 'primary-admin' && (
                      <button onClick={() => revoke(t.name)} className="text-red-400"><Trash2 size={14}/></button>
                    )}
                    {t.revoked && <span className="badge badge-mute">revoked</span>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between mb-4">
            <div className="font-bold flex items-center gap-2"><HardDrive size={16}/> Storage</div>
            <button onClick={cleanup} className="btn btn-ghost text-xs" data-testid="cleanup-btn">Run cleanup</button>
          </div>
          {storage && (
            <div className="space-y-2 text-sm">
              <Row label="Originals" v={fmtBytes(storage.original_bytes)} />
              <Row label="Enhanced" v={fmtBytes(storage.enhanced_bytes)} />
              <Row label="Thumbnails" v={fmtBytes(storage.thumbnail_bytes)} />
              <Row label="Temp" v={fmtBytes(storage.temp_bytes)} />
              <Row label="Backups" v={fmtBytes(storage.backup_bytes)} />
              <div className="border-t border-ink-700 pt-2 mt-2">
                <Row label="TOTAL" v={fmtBytes(storage.total_bytes)} bold />
              </div>
            </div>
          )}
        </div>

        <div className="card p-5">
          <div className="font-bold mb-4 flex items-center gap-2"><AlertCircle size={16}/> Active alerts</div>
          {alerts.length === 0 ? <div className="text-zinc-500 text-sm">No alerts</div> : (
            <ul className="space-y-2">
              {alerts.map(a => (
                <li key={a.id} className="flex items-center justify-between gap-2 bg-ink-800 px-3 py-2 rounded">
                  <div className="text-sm">{a.message}</div>
                  <span className={`badge ${a.severity === 'error' ? 'badge-red' : 'badge-amber'}`}>{a.severity}</span>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="card p-5">
          <div className="font-bold mb-4">Configuration</div>
          {config && (
            <div className="space-y-2 text-sm">
              <Row label="Max upload" v={`${config.max_upload_mb} MB`} />
              <Row label="Timeout" v={`${config.processing_timeout}s`} />
              <Row label="Cleanup days" v={config.cleanup_days} />
              <Row label="GPU mode" v={config.gpu_enabled} />
              <Row label="Tier override" v={config.tier_override} />
              <Row label="Data dir" v={<code className="font-mono text-xs">{config.data_dir}</code>} />
            </div>
          )}
        </div>

        <div className="card p-5 lg:col-span-2">
          <div className="font-bold mb-4">Recent system events</div>
          <table className="data">
            <thead><tr><th>Event</th><th>User</th><th>Description</th><th>When</th></tr></thead>
            <tbody>
              {logs.map((l, i) => (
                <tr key={i}>
                  <td><span className="badge badge-cyan">{l.event_type}</span></td>
                  <td className="font-mono text-xs">{l.user_id}</td>
                  <td className="text-zinc-400 text-sm">{l.description}</td>
                  <td className="font-mono text-xs text-zinc-500">{l.created_at?.slice(0,16).replace('T',' ')}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

function Row({ label, v, bold }) {
  return (
    <div className="flex justify-between">
      <span className="text-zinc-500">{label}</span>
      <span className={`font-mono ${bold ? 'text-acid font-bold' : ''}`}>{v}</span>
    </div>
  )
}
