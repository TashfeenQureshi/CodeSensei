import { useEffect, useState } from 'react'
import CodeEditor from './components/editor/CodeEditor'
import ReviewPanel from './components/review/ReviewPanel'
import { checkHealth, reviewCode } from './services/api'

const SAMPLE = `def divide(a, b):
    return a / b

print(divide(10, 0))
`

export default function App() {
  const [code, setCode] = useState(SAMPLE)
  const [backend, setBackend] = useState('checking')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [result, setResult] = useState(null)

  useEffect(() => {
    checkHealth()
      .then(() => setBackend('online'))
      .catch(() => setBackend('offline'))
  }, [])

  async function handleReview() {
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      setResult(await reviewCode(code))
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="h-screen flex flex-col bg-slate-900 text-slate-100">
      <header className="px-4 py-3 border-b border-slate-700 font-bold text-emerald-400">
        CodeSensei
        <span className="ml-4 text-xs font-normal text-slate-400">Backend: {backend}</span>
      </header>
      <div className="flex flex-1 min-h-0">
        <aside className="w-48 border-r border-slate-700 p-3 text-sm text-slate-400">
          <div className="mb-2 text-slate-100">Editor</div>
          <div className="mb-2">History</div>
        </aside>
        <main className="flex-1 flex flex-col min-w-0">
          <div className="flex-1 min-h-0">
            <CodeEditor value={code} onChange={setCode} />
          </div>
          <div className="flex gap-3 p-3 border-t border-slate-700">
            <button
              onClick={handleReview}
              disabled={loading}
              className="px-4 py-2 rounded bg-emerald-600 disabled:opacity-50"
            >
              {loading ? 'Reviewing...' : 'Review code'}
            </button>
            <button disabled className="px-4 py-2 rounded bg-slate-600 opacity-50">
              Generate tests
            </button>
          </div>
        </main>
        <section className="w-96 border-l border-slate-700 overflow-y-auto">
          <ReviewPanel loading={loading} error={error} result={result} />
        </section>
      </div>
    </div>
  )
}
