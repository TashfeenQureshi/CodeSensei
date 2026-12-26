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

function scoreColor(score) {
  if (score >= 80) return 'text-emerald-400'
  if (score >= 50) return 'text-amber-400'
  return 'text-red-400'
}

function Stat({ label, value }) {
  return (
    <div className="rounded bg-slate-800 p-2">
      <div className="text-xs text-slate-400">{label}</div>
      <div className="text-sm font-semibold text-slate-100">{value}</div>
    </div>
  )
}

function ScoreCard({ score, metrics }) {
  return (
    <div className="rounded border border-slate-700 bg-slate-800 p-3">
      <div className="flex items-baseline gap-2">
        <span className={`text-4xl font-bold ${scoreColor(score)}`}>{score}</span>
        <span className="text-sm text-slate-400">/ 100 quality score</span>
      </div>
      <p className="mb-3 text-xs text-slate-500">Educational estimate, not a certification.</p>
      {metrics.syntax_error && (
        <p className="mb-3 rounded bg-red-950 p-2 text-xs text-red-200">
          Syntax error: {metrics.syntax_error}
        </p>
      )}
      <div className="grid grid-cols-3 gap-2">
        <Stat label="Lines" value={metrics.total_lines} />
        <Stat label="Code" value={metrics.code_lines} />
        <Stat label="Comments" value={metrics.comment_lines} />
        <Stat label="Functions" value={metrics.function_count} />
        <Stat label="Classes" value={metrics.class_count} />
        <Stat label="Complexity (approx.)" value={metrics.complexity} />
      </div>
    </div>
  )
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
      <ScoreCard score={result.score} metrics={result.metrics} />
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
