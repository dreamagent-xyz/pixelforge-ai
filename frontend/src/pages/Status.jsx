import { useEffect, useState } from 'react'
import { api } from '../lib/api'
import { Cpu, HardDrive, Activity, Thermometer, Gauge, Server } from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, ResponsiveContainer, CartesianGrid, Tooltip, Legend } from 'recharts'

function Gauge2({ label, value, max = 100, unit = '%', color = '#c7ff3d' }) {
  const pct = Math.min(100, (value / max) * 100)
  return (
    <div className="card p-5">
      <div className="flex justify-between items-center mb-2">
        <span className="text-xs uppercase font-mono text-zinc-500">{label}</span>
        <span className="font-mono font-bold text-lg" style={{ color }}>{value?.toFixed?.(0) ?? value}{unit}</span>
      </div>
      <div className="h-2 bg-ink-700 rounded overflow-hidden">
        <div className="h-full transition-all" style={{ width: `${pct}%`, background: color }} />
      </div>
    </div>
  )
}

export default function Status() {
  const [status, setStatus] = useState(null)
  const [history, setHistory] = useState([])
  async function load() {
    const r = await api.get('/api/v1/status')
    setStatus(r.data)
    const h = await api.get('/api/v1/status/metrics/history?limit=40')
    setHistory(h.data.items)
  }
  useEffect(() => { load(); const iv = setInterval(load, 4000); return () => clearInterval(iv) }, [])
  if (!status) return <div className="p-8">Loading...</div>
  const hw = status.hardware
  const chartData = history.map(h => ({ t: h.timestamp?.slice(11,16), cpu: h.cpu_percent, ram: h.ram_percent, disk: h.disk_percent }))
  return (
    <div className="p-8 max-w-7xl">
      <div className="flex items-end justify-between mb-6">
        <div>
          <h1 className="text-4xl font-bold">Status</h1>
          <p className="text-zinc-400 mt-1 text-sm">Live system monitoring.</p>
        </div>
        <div className="flex gap-2">
          <span className="badge badge-acid">Health {status.health_score}</span>
          <span className={`badge ${hw.tier === 'high' ? 'badge-acid' : hw.tier === 'mid' ? 'badge-amber' : 'badge-mute'}`}>
            TIER {hw.tier.toUpperCase()}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 mb-6">
        <Gauge2 label="CPU" value={hw.cpu_percent} color="#c7ff3d" />
        <Gauge2 label="RAM" value={hw.ram_percent} color="#3dd9ff" />
        <Gauge2 label="Disk" value={hw.disk_percent} color="#ff9d3d" />
        {hw.gpu ? (
          <Gauge2 label="GPU" value={hw.gpu.utilization_pct} color="#ff6b6b" />
        ) : (
          <div className="card p-5">
            <div className="text-xs uppercase font-mono text-zinc-500">GPU</div>
            <div className="mt-2 text-sm text-zinc-400">No GPU detected — running on CPU.</div>
          </div>
        )}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <div className="flex items-center gap-2 mb-4"><Cpu size={16} className="text-acid"/><div className="font-bold">Hardware</div></div>
          <div className="space-y-2 text-sm">
            <Row label="CPUs" v={`${hw.cpu_count} (${hw.physical_cpu} physical)`} />
            <Row label="RAM" v={`${hw.ram_used_gb.toFixed(1)} / ${hw.ram_total_gb} GB`} />
            <Row label="Disk" v={`${hw.disk_used_gb.toFixed(0)} / ${hw.disk_total_gb} GB`} />
            {hw.gpu && (
              <>
                <Row label="GPU" v={hw.gpu.name} />
                <Row label="VRAM" v={`${hw.gpu.memory_used_mb.toFixed(0)} / ${hw.gpu.memory_total_mb.toFixed(0)} MB`} />
                <Row label="Temp" v={`${hw.gpu.temperature_c}°C`} />
              </>
            )}
            <Row label="Uptime" v={`${Math.floor(status.uptime_seconds/3600)}h ${Math.floor((status.uptime_seconds%3600)/60)}m`} />
          </div>
        </div>

        <div className="card p-5">
          <div className="flex items-center gap-2 mb-4"><Activity size={16} className="text-acid"/><div className="font-bold">Queue & today</div></div>
          <div className="space-y-2 text-sm">
            <Row label="Waiting" v={status.queue.waiting} />
            <Row label="In progress" v={status.queue.in_progress} />
            <Row label="Completed today" v={status.today.completed} />
            <Row label="Failed today" v={status.today.failed} />
          </div>
        </div>

        <div className="card p-5 lg:col-span-2">
          <div className="font-bold mb-4">Resource usage</div>
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2632" />
              <XAxis dataKey="t" stroke="#8b95a5" fontSize={11} />
              <YAxis stroke="#8b95a5" fontSize={11} />
              <Tooltip contentStyle={{ background: '#161b24', border: '1px solid #2a3140' }} />
              <Legend />
              <Line type="monotone" dataKey="cpu" stroke="#c7ff3d" dot={false} />
              <Line type="monotone" dataKey="ram" stroke="#3dd9ff" dot={false} />
              <Line type="monotone" dataKey="disk" stroke="#ff9d3d" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}

function Row({ label, v }) {
  return <div className="flex justify-between"><span className="text-zinc-500">{label}</span><span className="font-mono">{v}</span></div>
}
