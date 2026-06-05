import { useEffect, useState } from 'react'
import { api, imageUrl } from '../lib/api'
import { Image as ImageIcon, Clock, Database, CheckCircle2, AlertCircle, Loader2 } from 'lucide-react'
import { Link } from 'react-router-dom'

function StatCard({ label, value, icon: Icon, accent }) {
  return (
    <div className="card p-5">
      <div className="flex items-center justify-between">
        <span className="text-xs uppercase tracking-wider text-zinc-500 font-mono">{label}</span>
        <Icon size={16} className={accent || 'text-zinc-500'} />
      </div>
      <div className="mt-3 text-3xl font-bold font-mono">{value}</div>
    </div>
  )
}

function fmtMs(ms) {
  if (!ms) return '—'
  if (ms < 1000) return `${ms}ms`
  return `${(ms/1000).toFixed(1)}s`
}

export default function Dashboard() {
  const [overview, setOverview] = useState(null)
  const [jobs, setJobs] = useState([])
  useEffect(() => {
    api.get('/api/v1/analytics/overview').then(r => setOverview(r.data))
    api.get('/api/v1/jobs?limit=8').then(r => setJobs(r.data.items || []))
  }, [])
  return (
    <div className="p-8 max-w-7xl">
      <div className="flex items-end justify-between mb-8">
        <div>
          <h1 className="text-4xl font-bold">Overview</h1>
          <p className="text-zinc-400 mt-1 text-sm">Realtime processing and storage stats</p>
        </div>
        <Link to="/dashboard/enhancer" className="btn btn-primary" data-testid="cta-new-enhance">
          New enhancement
        </Link>
      </div>
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard label="Total Images" value={overview?.total_images ?? '—'} icon={ImageIcon} accent="text-acid" />
        <StatCard label="Total Jobs" value={overview?.total_jobs ?? '—'} icon={Database} accent="text-cyan-400" />
        <StatCard label="Avg Time" value={fmtMs(overview?.avg_processing_ms)} icon={Clock} accent="text-amber" />
        <StatCard label="Success Rate" value={`${overview?.success_rate ?? 0}%`} icon={CheckCircle2} accent="text-acid" />
      </div>

      <div className="card p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-bold text-lg">Recent jobs</h3>
          <Link to="/dashboard/history" className="text-xs text-acid hover:underline">View all →</Link>
        </div>
        {jobs.length === 0 ? (
          <div className="text-center py-12 text-zinc-500 text-sm">
            No jobs yet. Run your first enhancement.
          </div>
        ) : (
          <table className="data">
            <thead>
              <tr>
                <th>Output</th>
                <th>Type</th>
                <th>Status</th>
                <th>Time</th>
                <th>Quality</th>
                <th>Created</th>
              </tr>
            </thead>
            <tbody>
              {jobs.map(j => (
                <tr key={j.id} data-testid={`dash-job-${j.id}`}>
                  <td>
                    {j.output_thumb ? (
                      <img src={imageUrl(j.output_thumb)} alt="" className="w-10 h-10 object-cover rounded" />
                    ) : <div className="w-10 h-10 bg-ink-800 rounded grid place-items-center">{j.status==='processing' ? <Loader2 size={14} className="animate-spin"/> : '—'}</div>}
                  </td>
                  <td className="font-mono text-xs">{j.enhancement_type}</td>
                  <td>
                    <span className={`badge ${j.status==='completed'?'badge-acid':j.status==='failed'?'badge-red':j.status==='processing'?'badge-amber':'badge-mute'}`}>
                      {j.status}
                    </span>
                  </td>
                  <td className="font-mono text-xs">{fmtMs(j.processing_time_ms)}</td>
                  <td className="font-mono text-xs">{j.quality_score?.toFixed(1) || '—'}</td>
                  <td className="font-mono text-xs text-zinc-500">{j.created_at?.slice(0,16).replace('T',' ')}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
