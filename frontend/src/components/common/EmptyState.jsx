export default function EmptyState({ title, hint }) {
  return (
    <div className="flex flex-col items-center justify-center gap-2 p-8 text-center">
      <div className="flex h-10 w-10 items-center justify-center rounded-full bg-slate-800 text-sm font-bold text-accent-300">
        {'</>'}
      </div>
      <div className="text-sm font-medium text-slate-200">{title}</div>
      <p className="max-w-xs text-xs text-slate-500">{hint}</p>
    </div>
  )
}
