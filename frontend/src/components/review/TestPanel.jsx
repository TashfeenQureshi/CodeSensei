import { useState } from 'react'
import EmptyState from '../common/EmptyState'
import Spinner from '../common/Spinner'

const KIND_STYLES = {
  normal: 'bg-emerald-900 text-emerald-200',
  edge: 'bg-amber-900 text-amber-200',
  invalid: 'bg-sky-900 text-sky-200',
}

export default function TestPanel({ loading, error, result }) {
  const [copied, setCopied] = useState(false)

  async function handleCopy() {
    try {
      await navigator.clipboard.writeText(result.test_code)
      setCopied(true)
      setTimeout(() => setCopied(false), 1500)
    } catch {
      setCopied(false)
    }
  }

  if (loading) {
    return <Spinner label="Generating tests..." />
  }
  if (error) {
    return (
      <div className="m-4 rounded border border-red-700 bg-red-950 p-3 text-sm text-red-200">
        {error}
      </div>
    )
  }
  if (!result) {
    return (
      <EmptyState
        title="No tests yet"
        hint='Click "Generate tests" to get pytest suggestions for your code.'
      />
    )
  }
  return (
    <div className="p-4 space-y-3">
      <p className="text-xs text-slate-400">
        AI-generated suggestions. Save your code as solution.py next to the test file, review the tests, then run pytest yourself.
      </p>
      {result.test_cases.map((t, i) => (
        <div key={i} className="rounded border border-slate-700 bg-slate-800 p-3 text-sm">
          <div className="mb-1 flex items-center gap-2">
            <span className={`rounded px-2 py-0.5 text-xs ${KIND_STYLES[t.kind]}`}>{t.kind}</span>
            <span className="font-mono text-xs text-slate-300">{t.name}</span>
          </div>
          <p className="text-slate-300">{t.description}</p>
        </div>
      ))}
      <div className="flex items-center justify-between">
        <span className="text-sm font-semibold text-slate-100">test_solution.py</span>
        <button
          onClick={handleCopy}
          className="rounded bg-slate-700 px-3 py-1 text-xs hover:bg-slate-600"
        >
          {copied ? 'Copied' : 'Copy'}
        </button>
      </div>
      <pre className="overflow-x-auto rounded bg-slate-950 p-3 text-xs text-slate-200">
        {result.test_code}
      </pre>
    </div>
  )
}
