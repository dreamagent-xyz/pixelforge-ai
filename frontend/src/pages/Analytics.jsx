import { useEffect, useState } from 'react'
import { api } from '../lib/api'
import { BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, ResponsiveContainer, CartesianGrid, XAxis, YAxis, Tooltip, Legend } from 'recharts'

const COLORS = ['#c7ff3d', '#3dd9ff', '#ff9d3d', '#ff6b6b', '#a78bfa', '#34d399', '#fb7185', '#f59e0b']

export default function Analytics() {
  const [overview, setOverview] = useState(null)
  const [proc, setProc] = useState(null)
  const [errors, setErrors] = useState([])

  useEffect(() => {
    api.get('/api/v1/analytics/overview').then(r => setOverview(r.data))
    api.get('/api/v1/analytics/processing?days=14').then(r => setProc(r.data))
    api.get('/api/v1/analytics/errors').then(r => setErrors(r.data.items))
  }, [])

  if (!overview) return <div className="p-8">Loading...</div>

  return (
    <div className="p-8 max-w-7xl space-y-6">
      <div>
        <h1 className="text-4xl font-bold">Analytics</h1>
        <p className="text-zinc-400 mt-1 text-sm">Aggregate metrics across all processing.</p>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
        <Stat label="Total images" v={overview.total_images} />
        <Stat label="Total jobs" v={overview.total_jobs} />
        <Stat label="Success rate" v={`${overview.success_rate}%`} acid />
        <Stat label="Total compute" v={`${(overview.total_processing_ms/60000).toFixed(1)} min`} />
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <div className="font-bold mb-4">Jobs per day</div>
          <ResponsiveContainer width="100%" height={240}>
            <LineChart data={proc?.timeseries || []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2632" />
              <XAxis dataKey="date" stroke="#8b95a5" fontSize={10} />
              <YAxis stroke="#8b95a5" fontSize={11} />
              <Tooltip contentStyle={{ background: '#161b24', border: '1px solid #2a3140' }} />
              <Line type="monotone" dataKey="count" stroke="#c7ff3d" strokeWidth={2} dot={{ fill: '#c7ff3d', r: 3 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="card p-5">
          <div className="font-bold mb-4">Enhancement distribution</div>
          <ResponsiveContainer width="100%" height={240}>
            <PieChart>
              <Pie data={proc?.distribution || []} dataKey="count" nameKey="type" outerRadius={90} label={(e) => e.type?.replace('_', ' ')}>
                {(proc?.distribution || []).map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
              </Pie>
              <Tooltip contentStyle={{ background: '#161b24', border: '1px solid #2a3140' }} />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="card p-5 lg:col-span-2">
          <div className="font-bold mb-4">Top errors (7d)</div>
          {errors.length === 0 ? <div className="text-zinc-500 text-sm">No errors recorded</div> : (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={errors.slice(0, 10)}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1f2632" />
                <XAxis dataKey="error" stroke="#8b95a5" fontSize={10} angle={-15} textAnchor="end" height={50} />
                <YAxis stroke="#8b95a5" fontSize={11} />
                <Tooltip contentStyle={{ background: '#161b24', border: '1px solid #2a3140' }} />
                <Bar dataKey="count" fill="#ff6b6b" />
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>
    </div>
  )
}

function Stat({ label, v, acid }) {
  return (
    <div className="card p-5">
      <div className="text-xs uppercase tracking-wider text-zinc-500 font-mono">{label}</div>
      <div className={`mt-2 text-3xl font-bold font-mono ${acid ? 'text-acid' : ''}`}>{v}</div>
    </div>
  )
}
