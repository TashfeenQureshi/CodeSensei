const PROVIDER_STYLES = {
  mock: 'bg-amber-900 text-amber-200',
  gemini: 'bg-sky-900 text-sky-200',
}

function scoreColor(score) {
  if (score >= 80) return 'text-emerald-400'
  if (score >= 50) return 'text-amber-400'
  return 'text-red-400'
}

export default function HistoryList({ reviews, onOpen }) {
  return (
    <div className="border-t border-slate-700 pt-3">
      <div className="mb-2 text-slate-100">History</div>
      {reviews.length === 0 && (
        <p className="text-xs text-slate-500">No reviews yet.</p>
      )}
      <ul className="max-h-72 overflow-y-auto">
        {reviews.map((r) => (
          <li key={r.id}>
            <button
              onClick={() => onOpen(r.id)}
              title={r.source || 'pasted code'}
              className="block w-full rounded px-2 py-1 text-left text-xs hover:bg-slate-800"
            >
              <div className="flex items-center gap-2">
                <span className={`font-bold ${scoreColor(r.score)}`}>{r.score}</span>
                <span
                  className={`rounded px-1.5 py-0.5 ${
                    PROVIDER_STYLES[r.provider] || 'bg-slate-700 text-slate-200'
                  }`}
                >
                  {r.provider}
                </span>
                <span className="text-slate-500">
                  {r.finding_count} finding{r.finding_count === 1 ? '' : 's'}
                </span>
              </div>
              <div className="truncate text-slate-300">{r.source || 'pasted code'}</div>
              <div className="text-slate-500">{new Date(r.created_at).toLocaleString()}</div>
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}
