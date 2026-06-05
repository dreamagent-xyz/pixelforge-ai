import { useCallback, useEffect, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { api } from '../lib/api'
import { toast } from 'sonner'
import { UploadCloud, Layers, Trash2, Loader2, Play } from 'lucide-react'

export default function Batch() {
  const [files, setFiles] = useState([])
  const [enhancements, setEnhancements] = useState([])
  const [selected, setSelected] = useState('upscale_2x')
  const [batches, setBatches] = useState([])
  const [running, setRunning] = useState(false)

  useEffect(() => { api.get('/api/v1/enhancements').then(r => setEnhancements(r.data.items)) }, [])
  async function loadBatches() {
    const r = await api.get('/api/v1/batch')
    setBatches(r.data.items || [])
  }
  useEffect(() => { loadBatches() }, [])

  const onDrop = useCallback((accepted) => {
    setFiles(prev => [...prev, ...accepted])
  }, [])
  const { getRootProps, getInputProps, isDragActive } = useDropzone({ onDrop, accept: { 'image/*': [] } })

  async function runBatch() {
    if (files.length === 0) { toast.error('Add files'); return }
    setRunning(true)
    try {
      const imageIds = []
      for (const f of files) {
        const fd = new FormData(); fd.append('file', f)
        const r = await api.post('/api/v1/images/upload', fd)
        imageIds.push(r.data.id)
      }
      const r = await api.post('/api/v1/batch', {
        name: `Batch ${new Date().toLocaleTimeString()}`,
        image_ids: imageIds, enhancement_type: selected, settings: {}
      })
      toast.success(`Started batch of ${r.data.image_count} images`)
      setFiles([]); loadBatches()
    } catch (e) {
      toast.error(e.response?.data?.detail || 'Failed')
    } finally { setRunning(false) }
  }

  useEffect(() => {
    const iv = setInterval(loadBatches, 3000)
    return () => clearInterval(iv)
  }, [])

  return (
    <div className="p-8 max-w-7xl">
      <h1 className="text-4xl font-bold mb-1">Batch processing</h1>
      <p className="text-zinc-400 mb-8 text-sm">Queue dozens of images for the same enhancement pipeline.</p>

      <div className="grid lg:grid-cols-[1fr_320px] gap-6">
        <div className="space-y-4">
          <div {...getRootProps()} className={`card border-2 border-dashed p-10 text-center cursor-pointer ${isDragActive ? 'border-acid bg-acid/5' : 'border-ink-700 hover:border-acid/40'}`} data-testid="batch-dropzone">
            <input {...getInputProps()} />
            <UploadCloud size={28} className="mx-auto text-zinc-500" />
            <div className="mt-3 font-semibold">Drop multiple images</div>
            <div className="text-xs text-zinc-500 mt-1">{files.length} queued</div>
          </div>
          {files.length > 0 && (
            <div className="card p-4">
              <div className="text-xs uppercase font-mono text-zinc-500 mb-2">Files</div>
              <ul className="text-sm space-y-1 max-h-72 overflow-auto">
                {files.map((f, i) => (
                  <li key={i} className="flex justify-between gap-2 py-1 border-b border-ink-800 last:border-0">
                    <span className="truncate">{f.name}</span>
                    <span className="font-mono text-zinc-500 text-xs">{(f.size/1024).toFixed(0)}KB</span>
                    <button onClick={() => setFiles(p => p.filter((_, idx) => idx !== i))}><Trash2 size={14} className="text-zinc-500 hover:text-red-400"/></button>
                  </li>
                ))}
              </ul>
            </div>
          )}

          <div className="card p-5">
            <div className="font-bold mb-3 flex items-center gap-2"><Layers size={16}/> Past batches</div>
            {batches.length === 0 ? <div className="text-zinc-500 text-sm">No batches yet</div> : (
              <table className="data">
                <thead><tr><th>Name</th><th>Type</th><th>Done/Total</th><th>Failed</th><th>Status</th></tr></thead>
                <tbody>
                  {batches.map(b => (
                    <tr key={b.id} data-testid={`batch-row-${b.id}`}>
                      <td>{b.name}</td>
                      <td className="font-mono text-xs">{b.enhancement_type}</td>
                      <td className="font-mono text-xs">{b.completed_count || 0}/{b.image_count}</td>
                      <td className="font-mono text-xs">{b.failed_count || 0}</td>
                      <td><span className={`badge ${b.completed_count === b.image_count ? 'badge-acid' : 'badge-amber'}`}>{b.completed_count === b.image_count ? 'done' : 'running'}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>

        <div className="card p-5 h-fit space-y-3">
          <div className="text-xs uppercase font-mono text-zinc-500">Enhancement</div>
          <select value={selected} onChange={e => setSelected(e.target.value)} className="input" data-testid="batch-enhancement-select">
            {enhancements.map(e => <option key={e.id} value={e.id}>{e.label}</option>)}
          </select>
          <button onClick={runBatch} disabled={running || files.length === 0} className="btn btn-primary w-full justify-center" data-testid="run-batch-btn">
            {running ? <Loader2 className="animate-spin" size={14}/> : <Play size={14}/>}
            {running ? 'Uploading...' : `Process ${files.length} files`}
          </button>
        </div>
      </div>
    </div>
  )
}
