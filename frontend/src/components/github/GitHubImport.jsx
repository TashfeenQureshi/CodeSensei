import { useState } from 'react'
import { getRepoFile, listRepoFiles } from '../../services/api'

function formatSize(bytes) {
  return bytes < 1024 ? `${bytes} B` : `${(bytes / 1024).toFixed(1)} KB`
}

export default function GitHubImport({ onImport }) {
  const [url, setUrl] = useState('')
  const [listedUrl, setListedUrl] = useState('')
  const [listing, setListing] = useState(null)
  const [selected, setSelected] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function handleLoadFiles() {
    const trimmed = url.trim()
    setLoading(true)
    setError(null)
    setListing(null)
    setSelected(null)
    try {
      setListing(await listRepoFiles(trimmed))
      setListedUrl(trimmed)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  async function handlePick(file) {
    setLoading(true)
    setError(null)
    try {
      const data = await getRepoFile(listedUrl, file.path, listing.branch)
      setSelected(file.path)
      onImport({
        code: data.content,
        source: {
          owner: data.owner,
          repo: data.repo,
          branch: data.branch,
          path: data.path,
          sha: data.sha,
        },
      })
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mb-4 border-t border-slate-700 pt-3">
      <div className="mb-2 text-slate-100">Import from GitHub</div>
      <input
        value={url}
        onChange={(e) => setUrl(e.target.value)}
        onKeyDown={(e) => e.key === 'Enter' && !loading && url.trim() && handleLoadFiles()}
        placeholder="https://github.com/owner/repo"
        className="mb-2 w-full rounded border border-slate-600 bg-slate-800 px-2 py-1 text-xs text-slate-100"
      />
      <button
        onClick={handleLoadFiles}
        disabled={loading || !url.trim()}
        className="mb-2 w-full rounded bg-slate-600 px-2 py-1 text-xs disabled:opacity-50"
      >
        {loading ? 'Working...' : 'Load files'}
      </button>
      {error && (
        <div className="mb-2 rounded border border-red-700 bg-red-950 p-2 text-xs text-red-200">
          {error}
        </div>
      )}
      {listing && (
        <div>
          <p className="mb-1 text-xs text-slate-500">
            {listing.files.length} Python file(s) on branch {listing.branch}
          </p>
          {listing.truncated && (
            <p className="mb-1 text-xs text-amber-400">
              This repository is large, so the list may be incomplete.
            </p>
          )}
          {listing.files.length === 0 && (
            <p className="text-xs text-slate-500">No Python files found.</p>
          )}
          <ul className="max-h-64 overflow-y-auto">
            {listing.files.map((f) => (
              <li key={f.path}>
                <button
                  onClick={() => handlePick(f)}
                  disabled={f.too_large || loading}
                  title={f.path}
                  className={`block w-full truncate rounded px-2 py-1 text-left text-xs disabled:cursor-not-allowed disabled:opacity-40 ${
                    selected === f.path
                      ? 'bg-emerald-900 text-emerald-100'
                      : 'text-slate-300 hover:bg-slate-800'
                  }`}
                >
                  {f.path}{' '}
                  <span className="text-slate-500">
                    {f.too_large ? '(too large)' : formatSize(f.size)}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
