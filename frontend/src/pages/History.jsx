import { useEffect, useState } from 'react'
import { api, imageUrl } from '../lib/api'
import { Download, X } from 'lucide-react'

export default function History() {
  const [jobs, setJobs] = useState([])
  const [filter, setFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [selected, setSelected] = useState(null)

  async function load() {
    const r = await api.get('/api/v1/jobs', { params: { limit: 100, status: statusFilter || undefined } })
    setJobs(r.data.items)
  }
  useEffect(() => { load() }, [statusFilter])
  useEffect(() => { const iv = setInterval(load, 5000); return () => clearInterval(iv) }, [statusFilter])

  const visible = jobs.filter(j => !filter || j.enhancement_type.includes(filter))

  return (
    <div className="p-8 max-w-7xl">
      <h1 className="text-4xl font-bold mb-1">History</h1>
      <p className="text-zinc-400 mb-6 text-sm">Every processed image with full audit trail.</p>

      <div className="flex gap-3 mb-4">
        <input className="input flex-1" placeholder="Filter by enhancement..." value={filter} onChange={e => setFilter(e.target.value)} data-testid="history-search" />
        <select className="input w-48" value={statusFilter} onChange={e => setStatusFilter(e.target.value)} data-testid="history-status-filter">
          <option value="">All status</option>
          <option value="completed">Completed</option>
          <option value="processing">Processing</option>
          <option value="queued">Queued</option>
          <option value="failed">Failed</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </div>

      <div className="card overflow-hidden">
        <table className="data">
          <thead>
            <tr><th>Output</th><th>Type</th><th>Status</th><th>Time</th><th>Quality</th><th>Created</th><th></th></tr>
          </thead>
          <tbody>
            {visible.map(j => (
              <tr key={j.id} className="cursor-pointer" onClick={() => setSelected(j)} data-testid={`history-row-${j.id}`}>
                <td>{j.output_thumb ? <img src={imageUrl(j.output_thumb)} alt="" className="w-10 h-10 object-cover rounded" /> : <div className="w-10 h-10 bg-ink-800 rounded"/>}</td>
                <td className="font-mono text-xs">{j.enhancement_type}</td>
                <td><span className={`badge ${j.status==='completed'?'badge-acid':j.status==='failed'?'badge-red':j.status==='processing'?'badge-amber':'badge-mute'}`}>{j.status}</span></td>
                <td className="font-mono text-xs">{j.processing_time_ms ? `${(j.processing_time_ms/1000).toFixed(1)}s` : '—'}</td>
                <td className="font-mono text-xs">{j.quality_score?.toFixed(1) || '—'}</td>
                <td className="font-mono text-xs text-zinc-500">{j.created_at?.slice(0,16).replace('T',' ')}</td>
                <td>
                  {j.status === 'completed' && (
                    <button onClick={async (e) => {
                      e.stopPropagation()
                      const r = await api.get(`/api/v1/jobs/${j.id}/download`, { responseType: 'blob' })
                      const url = URL.createObjectURL(r.data)
                      const a = document.createElement('a'); a.href = url; a.download = `enhanced_${j.id}.${j.output_format || 'png'}`; a.click()
                    }} className="text-acid hover:underline text-xs"><Download size={14} /></button>
                  )}
                </td>
              </tr>
            ))}
            {visible.length === 0 && <tr><td colSpan="7" className="text-center text-zinc-500 py-12">No jobs match</td></tr>}
          </tbody>
        </table>
      </div>

      {selected && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm grid place-items-center p-6 z-50" onClick={() => setSelected(null)}>
          <div className="card max-w-3xl w-full p-6" onClick={e => e.stopPropagation()}>
            <div className="flex items-start justify-between mb-4">
              <div>
                <div className="font-mono text-xs text-zinc-500">JOB</div>
                <div className="font-bold">{selected.enhancement_type}</div>
              </div>
              <button onClick={() => setSelected(null)}><X size={18}/></button>
            </div>
            {selected.output_thumb && <img src={imageUrl(selected.output_thumb)} alt="" className="rounded mb-4 max-h-96 mx-auto"/>}
            <pre className="bg-ink-900 p-3 rounded text-xs overflow-auto font-mono max-h-60">{JSON.stringify(selected, null, 2)}</pre>
          </div>
        </div>
      )}
    </div>
  )
}
