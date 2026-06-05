import { useEffect, useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { api, imageUrl } from '../lib/api'
import { toast } from 'sonner'
import { UploadCloud, Sparkles, Download, Loader2, ArrowLeftRight, RotateCcw } from 'lucide-react'

function CompareSlider({ leftImage, rightImage }) {
  const [x, setX] = useState(50)
  return (
    <div style={{ position: 'relative', width: '100%', userSelect: 'none' }}>
      <img src={rightImage} style={{ width: '100%', display: 'block' }} alt='' />
      <div style={{ position: 'absolute', inset: 0, width: x + '%', overflow: 'hidden' }}>
        <img src={leftImage} style={{ width: 100/(x/100) + '%', display: 'block', maxWidth: 'none' }} alt='' />
      </div>
      <div style={{ position: 'absolute', top: 0, bottom: 0, left: x + '%', width: 2, background: '#c7ff3d', transform: 'translateX(-1px)' }} />
      <input type='range' min='0' max='100' value={x} onChange={(e) => setX(Number(e.target.value))}
             style={{ position: 'absolute', inset: 0, width: '100%', opacity: 0, cursor: 'ew-resize' }} />
    </div>
  )
}

export default function Enhancer() {
  const [enhancements, setEnhancements] = useState([])
  const [selected, setSelected] = useState('upscale_2x')
  const [params, setParams] = useState({})
  const [image, setImage] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [job, setJob] = useState(null)
  const [polling, setPolling] = useState(false)

  useEffect(() => {
    api.get('/api/v1/enhancements').then(r => setEnhancements(r.data.items))
  }, [])

  useEffect(() => {
    const e = enhancements.find(x => x.id === selected)
    if (e) setParams({ ...e.params })
  }, [selected, enhancements])

  const onDrop = useCallback(async (files) => {
    const f = files[0]; if (!f) return
    setUploading(true); setJob(null)
    try {
      const fd = new FormData(); fd.append('file', f)
      const r = await api.post('/api/v1/images/upload', fd)
      setImage(r.data)
      toast.success('Image uploaded')
    } catch (e) {
      toast.error(e.response?.data?.detail || 'Upload failed')
    } finally { setUploading(false) }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop, multiple: false, accept: { 'image/*': [] }
  })

  async function start() {
    if (!image) { toast.error('Upload an image first'); return }
    const r = await api.post('/api/v1/process', {
      image_id: image.id, enhancement_type: selected, settings: params
    })
    setJob(r.data); setPolling(true); toast.success('Job queued')
  }

  useEffect(() => {
    if (!polling || !job?.id) return
    const iv = setInterval(async () => {
      const r = await api.get(`/api/v1/jobs/${job.id}`)
      setJob(r.data)
      if (['completed', 'failed', 'cancelled'].includes(r.data.status)) {
        setPolling(false); clearInterval(iv)
        if (r.data.status === 'completed') toast.success(`Done in ${(r.data.processing_time_ms/1000).toFixed(1)}s`)
        if (r.data.status === 'failed') toast.error(r.data.error_message || 'Failed')
      }
    }, 1500)
    return () => clearInterval(iv)
  }, [polling, job?.id])

  function paramInput(k, v) {
    if (typeof v === 'number') {
      return (
        <div key={k} className="space-y-1">
          <div className="flex justify-between text-xs"><span className="text-zinc-400">{k}</span><span className="font-mono text-acid">{params[k]}</span></div>
          <input type="range" min={k.includes('scale') ? 1 : 0} max={k.includes('scale') ? 8 : 100}
                 step={k.includes('scale') ? 1 : 1}
                 value={params[k]} onChange={(e) => setParams(p => ({...p, [k]: Number(e.target.value)}))}
                 className="w-full accent-acid" data-testid={`param-${k}`} />
        </div>
      )
    }
    if (typeof v === 'boolean') {
      return (
        <label key={k} className="flex items-center gap-2 text-sm cursor-pointer">
          <input type="checkbox" checked={!!params[k]} onChange={(e) => setParams(p => ({...p, [k]: e.target.checked}))} data-testid={`param-${k}`} />
          <span className="text-zinc-400">{k}</span>
        </label>
      )
    }
    return (
      <div key={k} className="space-y-1">
        <div className="text-xs text-zinc-400">{k}</div>
        <input className="input" value={params[k] || ''} onChange={(e) => setParams(p => ({...p, [k]: e.target.value}))} data-testid={`param-${k}`} />
      </div>
    )
  }

  function reset() {
    setImage(null); setJob(null); setPolling(false)
  }

  return (
    <div className="p-8 max-w-7xl">
      <div className="flex items-end justify-between mb-6">
        <div>
          <h1 className="text-4xl font-bold">Enhancer</h1>
          <p className="text-zinc-400 mt-1 text-sm">Upload, configure, enhance — all offline.</p>
        </div>
        {image && (
          <button onClick={reset} className="btn btn-ghost" data-testid="reset-btn"><RotateCcw size={14} /> Reset</button>
        )}
      </div>

      <div className="grid lg:grid-cols-[1fr_320px] gap-6">
        <div className="space-y-6">
          {!image ? (
            <div {...getRootProps()} data-testid="upload-dropzone"
                 className={`card border-2 border-dashed p-12 text-center cursor-pointer transition-colors ${isDragActive ? 'border-acid bg-acid/5' : 'border-ink-700 hover:border-acid/40'}`}>
              <input {...getInputProps()} />
              {uploading ? (
                <div className="flex flex-col items-center gap-3 text-zinc-400">
                  <Loader2 className="animate-spin" /> uploading...
                </div>
              ) : (
                <div className="flex flex-col items-center gap-3">
                  <UploadCloud size={36} className="text-zinc-500" />
                  <div className="font-semibold">Drop image here or click to upload</div>
                  <div className="text-xs text-zinc-500">PNG • JPG • WEBP • TIFF • BMP • GIF</div>
                </div>
              )}
            </div>
          ) : (
            <div className="card overflow-hidden">
              {job?.status === 'completed' && job.output_thumb ? (
                <div className="compare-slider relative bg-ink-950" style={{ minHeight: 380 }}>
                  <CompareSlider
                    leftImage={imageUrl(image.thumb_path)} rightImage={imageUrl(job.output_thumb)}
                  />
                </div>
              ) : (
                <div className="grid place-items-center bg-ink-950 p-8">
                  <img src={imageUrl(image.thumb_path)} alt="" className="max-h-[420px] rounded" />
                </div>
              )}
              <div className="p-4 border-t border-ink-700 flex items-center justify-between text-xs">
                <div className="font-mono text-zinc-500">{image.filename} • {image.width}×{image.height} • {(image.size_bytes/1024).toFixed(0)} KB</div>
                {job?.status === 'completed' && (
                  <a href={`${import.meta.env.VITE_API_URL || ''}/api/v1/jobs/${job.id}/download`}
                     onClick={async (e) => {
                       e.preventDefault()
                       const r = await api.get(`/api/v1/jobs/${job.id}/download`, { responseType: 'blob' })
                       const url = URL.createObjectURL(r.data)
                       const a = document.createElement('a'); a.href = url
                       a.download = `enhanced_${image.filename}`; a.click()
                     }}
                     className="btn btn-primary" data-testid="download-enhanced-btn">
                    <Download size={14} /> Download
                  </a>
                )}
                {job?.status === 'processing' && (
                  <span className="badge badge-amber"><Loader2 size={12} className="animate-spin"/> processing</span>
                )}
                {job?.status === 'queued' && <span className="badge badge-mute">queued</span>}
              </div>
            </div>
          )}
        </div>

        <div className="card p-5 space-y-4">
          <div>
            <div className="text-xs uppercase tracking-wider text-zinc-500 font-mono mb-2">Enhancement</div>
            <select value={selected} onChange={(e) => setSelected(e.target.value)} className="input" data-testid="enhancement-select">
              {enhancements.map(e => <option key={e.id} value={e.id}>{e.label}</option>)}
            </select>
          </div>
          {Object.keys(params).length > 0 && (
            <div className="space-y-3 pt-3 border-t border-ink-700">
              <div className="text-xs uppercase tracking-wider text-zinc-500 font-mono">Parameters</div>
              {Object.entries(params).map(([k, v]) => paramInput(k, v))}
            </div>
          )}
          <div className="pt-3 border-t border-ink-700">
            <div className="text-xs uppercase tracking-wider text-zinc-500 font-mono mb-2">Output</div>
            <select value={params.output_format || 'png'} onChange={(e) => setParams(p => ({...p, output_format: e.target.value}))} className="input" data-testid="output-format-select">
              <option value="png">PNG (lossless)</option>
              <option value="jpg">JPG (compressed)</option>
              <option value="webp">WEBP (modern)</option>
            </select>
          </div>
          <button onClick={start} disabled={!image || polling} className="btn btn-primary w-full justify-center disabled:opacity-50" data-testid="start-enhance-btn">
            {polling ? <Loader2 className="animate-spin" size={14}/> : <Sparkles size={14}/>}
            {polling ? 'Processing...' : 'Enhance'}
          </button>
          {job?.metadata?.quality && (
            <div className="text-xs space-y-1 pt-3 border-t border-ink-700">
              <div className="flex justify-between"><span className="text-zinc-500">Quality score</span><span className="font-mono text-acid">{job.quality_score.toFixed(1)}</span></div>
              <div className="flex justify-between"><span className="text-zinc-500">Sharpness</span><span className="font-mono">{job.metadata.quality.sharpness}</span></div>
              <div className="flex justify-between"><span className="text-zinc-500">Contrast</span><span className="font-mono">{job.metadata.quality.contrast}</span></div>
              {job.metadata.faces > 0 && <div className="flex justify-between"><span className="text-zinc-500">Faces</span><span className="font-mono">{job.metadata.faces}</span></div>}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
