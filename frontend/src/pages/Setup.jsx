import { Link } from 'react-router-dom'
import { Copy, Check, ArrowLeft } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

export default function Setup() {
  const [copied, setCopied] = useState(false)
  const token = 'soul@123soul@123soul@123soul@123soul@123soul@123'
  function copy() {
    navigator.clipboard.writeText(token).then(() => {
      setCopied(true); toast.success('Token copied')
      setTimeout(() => setCopied(false), 1500)
    })
  }
  return (
    <div className="min-h-screen grain px-4 py-12">
      <div className="max-w-2xl mx-auto relative z-10">
        <Link to="/" className="text-zinc-500 hover:text-acid text-sm inline-flex items-center gap-2 mb-6">
          <ArrowLeft size={14}/> back
        </Link>
        <h1 className="text-4xl font-bold mb-2">First-time setup</h1>
        <p className="text-zinc-400">Use the admin token below to sign in. Keep it secret.</p>

        <div className="card p-6 mt-8" data-testid="setup-token-card">
          <div className="text-xs font-mono uppercase text-zinc-500 mb-2">Admin Token</div>
          <div className="flex items-center gap-2">
            <code className="flex-1 bg-ink-900 border border-ink-700 rounded-lg px-3 py-3 text-sm font-mono break-all text-acid" data-testid="admin-token-display">{token}</code>
            <button onClick={copy} className="btn btn-ghost" data-testid="copy-token-btn">
              {copied ? <Check size={16}/> : <Copy size={16}/>}
            </button>
          </div>
          <p className="text-xs text-zinc-500 mt-4">
            Stored in <code className="font-mono text-zinc-400">backend/.env → ADMIN_TOKEN</code>.
            To rotate, edit the env file and restart the backend.
          </p>
        </div>

        <div className="card p-6 mt-4">
          <div className="font-semibold mb-3">Next steps</div>
          <ol className="text-sm text-zinc-400 list-decimal pl-5 space-y-2">
            <li>Copy the token above</li>
            <li>Go to <Link to="/login" className="text-acid">Sign in</Link></li>
            <li>Paste the token and submit</li>
            <li>Start enhancing images from the dashboard</li>
          </ol>
        </div>
      </div>
    </div>
  )
}
