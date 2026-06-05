import { Link } from 'react-router-dom'
import { Zap, Cpu, Lock, Server, Sparkles, ArrowRight, Image as ImageIcon, ShieldCheck, Activity } from 'lucide-react'

const features = [
  { icon: Sparkles, title: 'Real-ESRGAN Upscale', desc: '2x / 4x / 8x with tile processing for 8K+ images' },
  { icon: ImageIcon, title: 'GFPGAN Face Restore', desc: 'Detect, restore, retouch & privacy-blur faces' },
  { icon: Activity, title: 'Old Photo Repair', desc: 'Scratch removal, inpainting, color restoration' },
  { icon: Cpu, title: 'Auto-Tier Detection', desc: 'Adapts to LOW / MID / HIGH hardware on first boot' },
  { icon: Lock, title: '100% Offline', desc: 'Air-gapped processing. Your images never leave the server' },
  { icon: Server, title: 'Self-Hosted', desc: 'Deploy on any Ubuntu VPS. Single command install' },
]

export default function Landing() {
  return (
    <div className="min-h-screen grain relative">
      <nav className="relative z-10 max-w-7xl mx-auto px-6 py-6 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-md bg-acid grid place-items-center font-mono font-black text-ink-950">P</div>
          <div className="font-mono font-bold tracking-tight">PIXELFORGE<span className="text-acid">_AI</span></div>
        </div>
        <div className="flex items-center gap-2">
          <Link to="/setup" className="btn btn-ghost" data-testid="setup-link">Setup</Link>
          <Link to="/login" className="btn btn-primary" data-testid="get-started-btn">Sign in <ArrowRight size={16} /></Link>
        </div>
      </nav>

      <section className="relative z-10 max-w-7xl mx-auto px-6 pt-20 pb-24">
        <div className="badge badge-acid mb-6"><Zap size={12} /> v1.0 — Production Ready</div>
        <h1 className="text-5xl sm:text-6xl lg:text-7xl font-bold leading-[0.95] tracking-tight max-w-4xl">
          Enterprise image AI<br />
          <span className="text-acid">runs entirely</span> on your VPS.
        </h1>
        <p className="mt-7 max-w-2xl text-lg text-ink-600/90 text-zinc-400">
          Self-hosted Real-ESRGAN, GFPGAN, CodeFormer and 15+ enhancement pipelines.
          Auto-detects CPU / GPU tier and installs the right models. No cloud. No telemetry.
        </p>
        <div className="mt-10 flex flex-wrap gap-3">
          <Link to="/login" className="btn btn-primary" data-testid="hero-cta-signin">
            Sign in with token <ArrowRight size={16} />
          </Link>
          <Link to="/setup" className="btn btn-ghost" data-testid="hero-cta-setup">View first-time setup</Link>
        </div>

        <div className="mt-20 grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {features.map((f) => {
            const Icon = f.icon
            return (
              <div key={f.title} className="card p-6 hover:border-acid/40 transition-colors fade-up" data-testid={`feature-${f.title.toLowerCase().replace(/[^a-z]/g,'-')}`}>
                <Icon className="text-acid" size={22} />
                <div className="mt-4 font-semibold">{f.title}</div>
                <div className="mt-1 text-sm text-zinc-400">{f.desc}</div>
              </div>
            )
          })}
        </div>

        <div className="mt-20 card p-8 flex flex-col md:flex-row gap-8 items-start">
          <div className="flex-1">
            <div className="badge badge-cyan mb-4"><ShieldCheck size={12} /> Air-gapped</div>
            <h3 className="text-2xl font-bold">Three hardware tiers. One stack.</h3>
            <p className="mt-3 text-zinc-400 text-sm leading-relaxed">
              On first launch PIXELFORGE_AI probes your CPU, RAM and GPU then activates the right
              processing pipeline — from OpenCV-only on small boxes to full Real-ESRGAN + GFPGAN on GPU hosts.
            </p>
          </div>
          <div className="grid grid-cols-3 gap-3 w-full md:w-auto">
            {['LOW','MID','HIGH'].map((t, i) => (
              <div key={t} className="text-center px-5 py-4 bg-ink-800 rounded-xl border border-ink-700">
                <div className="font-mono text-xs text-zinc-500">TIER</div>
                <div className={`font-mono font-bold text-lg mt-1 ${i===0?'text-zinc-300':i===1?'text-amber':'text-acid'}`}>{t}</div>
                <div className="text-[10px] text-zinc-500 mt-1">
                  {i===0?'≤4 CPU': i===1?'8 CPU+RAM':'GPU enabled'}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  )
}
