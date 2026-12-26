const SEVERITY_STYLES = {
  high: 'bg-red-900 text-red-200',
  medium: 'bg-amber-900 text-amber-200',
  low: 'bg-sky-900 text-sky-200',
}

const CATEGORY_LABELS = {
  bug: 'Bug',
  bad_practice: 'Bad practice',
  security: 'Security',
}

export default function ReviewPanel({ loading, error, result }) {
  if (loading) {
    return <p className="p-4 text-sm text-slate-400">Reviewing your code...</p>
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
      <p className="p-4 text-sm text-slate-500">
        Click "Review code" to see feedback here.
      </p>
    )
  }
  return (
    <div className="p-4 space-y-3">
      <p className="text-sm font-semibold text-slate-100">{result.summary}</p>
      {result.findings.length === 0 && (
        <p className="text-sm text-emerald-400">No issues found.</p>
      )}
      {result.findings.map((f, i) => (
        <div key={i} className="rounded border border-slate-700 bg-slate-800 p-3 text-sm">
          <div className="mb-1 flex items-center gap-2">
            <span className="text-xs text-slate-400">Line {f.line}</span>
            <span className={`rounded px-2 py-0.5 text-xs ${SEVERITY_STYLES[f.severity]}`}>
              {f.severity}
            </span>
            <span className="text-xs text-slate-400">{CATEGORY_LABELS[f.category]}</span>
          </div>
          <div className="font-semibold text-slate-100">{f.title}</div>
          <p className="mt-1 text-slate-300">{f.explanation}</p>
          <p className="mt-1 text-emerald-300">Fix: {f.suggestion}</p>
        </div>
      ))}
    </div>
  )
}
