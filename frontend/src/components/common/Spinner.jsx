export default function Spinner({ label }) {
  return (
    <div className="flex items-center gap-3 p-4 text-sm text-slate-400" role="status">
      <span className="h-4 w-4 animate-spin rounded-full border-2 border-slate-600 border-t-accent-400" />
      {label}
    </div>
  )
}
