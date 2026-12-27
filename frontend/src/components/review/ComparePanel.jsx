import EmptyState from '../common/EmptyState'
import Spinner from '../common/Spinner'

const PROVIDER_STYLES = {
  mock: 'bg-amber-900 text-amber-200',
  gemini: 'bg-sky-900 text-sky-200',
}

function diffLineClass(line) {
  if (line.startsWith('+++') || line.startsWith('---')) return 'text-slate-500'
  if (line.startsWith('+')) return 'bg-emerald-950 text-emerald-300'
  if (line.startsWith('-')) return 'bg-red-950 text-red-300'
  if (line.startsWith('@@')) return 'text-sky-400'
  return 'text-slate-400'
}

function Side({ label, review }) {
  return (
    <div className="flex-1 rounded border border-slate-700 bg-slate-800 p-2 text-xs">
      <div className="text-slate-400">
        {label} (#{review.id})
      </div>
      <div className="flex items-center gap-2">
        <span className="text-2xl font-bold text-slate-100">{review.score}</span>
        <span
          className={`rounded px-1.5 py-0.5 ${
            PROVIDER_STYLES[review.provider] || 'bg-slate-700 text-slate-200'
          }`}
        >
          {review.provider}
        </span>
      </div>
      <div className="truncate text-slate-500">{review.source || 'pasted code'}</div>
    </div>
  )
}

function FindingGroup({ title, items, titleClass }) {
  return (
    <div>
      <div className={`mb-1 text-sm font-semibold ${titleClass}`}>
        {title} ({items.length})
      </div>
      {items.length === 0 && <p className="text-xs text-slate-500">None</p>}
      {items.map((f, i) => (
        <div key={i} className="mb-1 rounded bg-slate-800 p-2 text-xs text-slate-300">
          <span className="text-slate-500">
            {f.severity} / {f.category}
          </span>{' '}
          {f.title}
        </div>
      ))}
    </div>
  )
}

export default function ComparePanel({ loading, error, result }) {
  if (loading) {
    return <Spinner label="Comparing..." />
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
        title="Nothing to compare yet"
        hint='Tick two reviews in the History list, then click "Compare".'
      />
    )
  }
  const change = result.score_change
  const changeClass =
    change > 0 ? 'text-emerald-400' : change < 0 ? 'text-red-400' : 'text-slate-300'
  const rows = [
    ['Lines', result.metrics_before.total_lines, result.metrics_after.total_lines],
    ['Functions', result.metrics_before.function_count, result.metrics_after.function_count],
    ['Complexity', result.metrics_before.complexity, result.metrics_after.complexity],
  ]
  return (
    <div className="space-y-4 p-4">
      <div className="flex gap-2">
        <Side label="Before" review={result.before} />
        <Side label="After" review={result.after} />
      </div>
      <p className={`text-lg font-bold ${changeClass}`}>
        Score change: {change > 0 ? '+' : ''}
        {change}
      </p>
      <table className="w-full text-xs text-slate-300">
        <thead>
          <tr className="text-left text-slate-500">
            <th>Metric</th>
            <th>Before</th>
            <th>After</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(([label, a, b]) => (
            <tr key={label}>
              <td>{label}</td>
              <td>{a}</td>
              <td>{b}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <FindingGroup title="Fixed" items={result.fixed} titleClass="text-emerald-400" />
      <FindingGroup title="New" items={result.new} titleClass="text-red-400" />
      <FindingGroup title="Unchanged" items={result.unchanged} titleClass="text-slate-300" />
      <p className="text-xs text-slate-500">
        Findings are matched by category and title, so this is an approximation.
      </p>
      <div>
        <div className="mb-1 text-sm font-semibold text-slate-100">Code changes</div>
        {result.code_diff.length === 0 ? (
          <p className="text-xs text-slate-500">No code changes.</p>
        ) : (
          <pre className="overflow-x-auto rounded bg-slate-950 p-2 text-xs">
            {result.code_diff.map((line, i) => (
              <div key={i} className={diffLineClass(line)}>
                {line || ' '}
              </div>
            ))}
          </pre>
        )}
        {result.diff_truncated && (
          <p className="mt-1 text-xs text-amber-400">The diff was cut at 400 lines.</p>
        )}
      </div>
    </div>
  )
}
