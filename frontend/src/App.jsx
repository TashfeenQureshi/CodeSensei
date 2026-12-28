import { useEffect, useState } from 'react'
import CodeEditor from './components/editor/CodeEditor'
import ReviewPanel from './components/review/ReviewPanel'
import TestPanel from './components/review/TestPanel'
import ComparePanel from './components/review/ComparePanel'
import GitHubImport from './components/github/GitHubImport'
import HistoryList from './components/review/HistoryList'
import {
  checkHealth,
  compareReviews,
  generateTests,
  getReview,
  listReviews,
  reviewCode,
} from './services/api'

const SAMPLE = `def divide(a, b):
    return a / b

print(divide(10, 0))
`

const STATUS_STYLES = {
  online: 'bg-emerald-400',
  offline: 'bg-red-500',
  checking: 'bg-amber-400',
}

const TABS = [
  ['review', 'Review'],
  ['tests', 'Tests'],
  ['compare', 'Compare'],
]

export default function App() {
  const [code, setCode] = useState(SAMPLE)
  const [backend, setBackend] = useState('checking')
  const [tab, setTab] = useState('review')
  const [menuOpen, setMenuOpen] = useState(false)
  const [source, setSource] = useState(null)
  const [history, setHistory] = useState([])
  const [selectedIds, setSelectedIds] = useState([])

  const [reviewLoading, setReviewLoading] = useState(false)
  const [reviewError, setReviewError] = useState(null)
  const [reviewResult, setReviewResult] = useState(null)

  const [testLoading, setTestLoading] = useState(false)
  const [testError, setTestError] = useState(null)
  const [testResult, setTestResult] = useState(null)

  const [compareLoading, setCompareLoading] = useState(false)
  const [compareError, setCompareError] = useState(null)
  const [compareResult, setCompareResult] = useState(null)

  const busy = reviewLoading || testLoading

  useEffect(() => {
    listReviews().then(setHistory).catch(() => {})
  }, [])

  useEffect(() => {
    checkHealth()
      .then(() => setBackend('online'))
      .catch(() => setBackend('offline'))
  }, [])

  function refreshHistory() {
    listReviews().then(setHistory).catch(() => {})
  }

  async function handleReview() {
    setTab('review')
    setReviewLoading(true)
    setReviewError(null)
    setReviewResult(null)
    try {
      const label = source
        ? `${source.owner}/${source.repo}@${source.branch}:${source.path}`
        : undefined
      setReviewResult(await reviewCode(code, label))
      refreshHistory()
    } catch (e) {
      setReviewError(e.message)
    } finally {
      setReviewLoading(false)
    }
  }

  async function handleGenerateTests() {
    setTab('tests')
    setTestLoading(true)
    setTestError(null)
    setTestResult(null)
    try {
      setTestResult(await generateTests(code))
    } catch (e) {
      setTestError(e.message)
    } finally {
      setTestLoading(false)
    }
  }

  function handleImport({ code: imported, source: src }) {
    setCode(imported)
    setSource(src)
    setReviewResult(null)
    setReviewError(null)
    setTestResult(null)
    setTestError(null)
    setMenuOpen(false)
  }

  async function handleOpenReview(id) {
    setTab('review')
    setMenuOpen(false)
    try {
      const stored = await getReview(id)
      setCode(stored.code)
      setSource(null)
      setReviewError(null)
      setReviewResult(stored)
    } catch (e) {
      setReviewResult(null)
      setReviewError(e.message)
    }
  }

  function handleToggleSelect(id) {
    setSelectedIds((ids) => {
      if (ids.includes(id)) return ids.filter((x) => x !== id)
      return ids.length >= 2 ? [ids[1], id] : [...ids, id]
    })
  }

  async function handleCompare() {
    const [before, after] = [...selectedIds].sort((x, y) => x - y)
    setTab('compare')
    setMenuOpen(false)
    setCompareLoading(true)
    setCompareError(null)
    setCompareResult(null)
    try {
      setCompareResult(await compareReviews(before, after))
    } catch (e) {
      setCompareError(e.message)
    } finally {
      setCompareLoading(false)
    }
  }

  const tabClass = (name) =>
    `px-4 py-2 text-sm font-medium ${
      tab === name
        ? 'border-b-2 border-accent-400 text-slate-100'
        : 'text-slate-400 hover:text-slate-200'
    }`

  return (
    <div className="flex h-screen flex-col bg-slate-950 text-slate-100">
      <header className="flex items-center gap-3 border-b border-slate-800 bg-slate-900 px-4 py-3">
        <button
          onClick={() => setMenuOpen((open) => !open)}
          aria-label="Toggle menu"
          className="rounded border border-slate-700 px-2 py-1 text-sm text-slate-300 hover:bg-slate-800 lg:hidden"
        >
          Menu
        </button>
        <div className="flex h-8 w-8 items-center justify-center brand-gradient rounded-lg text-sm font-bold">
          {'</>'}
        </div>
        <div>
          <div className="font-bold leading-tight text-accent-300">CodeSensei</div>
          <div className="hidden text-xs text-slate-400 sm:block">
            AI code review and test generation for beginner Python programmers
          </div>
        </div>
        <div className="ml-auto flex items-center gap-2 text-xs text-slate-400">
          <span className={`h-2 w-2 rounded-full ${STATUS_STYLES[backend]}`} />
          Backend: {backend}
        </div>
      </header>

      <div className="relative flex min-h-0 flex-1">
        <aside
          className={`${
            menuOpen ? 'absolute inset-y-0 left-0 z-20 block shadow-2xl' : 'hidden'
          } w-72 shrink-0 overflow-y-auto border-r border-slate-800 bg-slate-900 p-3 text-sm text-slate-400 lg:static lg:block lg:shadow-none`}
        >
          <GitHubImport onImport={handleImport} />
          <HistoryList
            reviews={history}
            onOpen={handleOpenReview}
            selectedIds={selectedIds}
            onToggle={handleToggleSelect}
            onCompare={handleCompare}
          />
        </aside>
        {menuOpen && (
          <div
            onClick={() => setMenuOpen(false)}
            className="absolute inset-0 z-10 bg-black/50 lg:hidden"
          />
        )}

        <div className="flex min-h-0 min-w-0 flex-1 flex-col overflow-y-auto lg:flex-row lg:overflow-hidden">
          <main className="flex h-[60vh] min-h-[320px] min-w-0 shrink-0 flex-col lg:h-auto lg:flex-1">
            {source && (
              <div className="truncate border-b border-slate-800 bg-slate-900 px-3 py-1 text-xs text-slate-400">
                Imported: {source.owner}/{source.repo} @ {source.branch} : {source.path} (rev{' '}
                {source.sha.slice(0, 7)})
              </div>
            )}
            <div className="min-h-0 flex-1">
              <CodeEditor value={code} onChange={setCode} findings={reviewResult?.findings} />
            </div>
            <div className="flex flex-wrap gap-3 border-t border-slate-800 bg-slate-900 p-3">
              <button
                onClick={handleReview}
                disabled={busy}
                className="rounded-lg bg-accent-600 px-4 py-2 text-sm font-medium text-white shadow-lg shadow-accent-600/20 hover:bg-accent-500 disabled:opacity-50"
              >
                {reviewLoading ? 'Reviewing...' : 'Review code'}
              </button>
              <button
                onClick={handleGenerateTests}
                disabled={busy}
                className="rounded-lg bg-slate-700 px-4 py-2 text-sm font-medium hover:bg-slate-600 disabled:opacity-50"
              >
                {testLoading ? 'Generating...' : 'Generate tests'}
              </button>
            </div>
          </main>

          <section className="flex h-[420px] shrink-0 flex-col border-t border-slate-800 bg-slate-900 lg:h-auto lg:w-[26rem] lg:border-l lg:border-t-0">
            <div className="flex border-b border-slate-800">
              {TABS.map(([id, label]) => (
                <button key={id} onClick={() => setTab(id)} className={tabClass(id)}>
                  {label}
                </button>
              ))}
            </div>
            <div className="min-h-0 flex-1 overflow-y-auto">
              {tab === 'review' && (
                <ReviewPanel loading={reviewLoading} error={reviewError} result={reviewResult} />
              )}
              {tab === 'tests' && (
                <TestPanel loading={testLoading} error={testError} result={testResult} />
              )}
              {tab === 'compare' && (
                <ComparePanel
                  loading={compareLoading}
                  error={compareError}
                  result={compareResult}
                />
              )}
            </div>
          </section>
        </div>
      </div>
    </div>
  )
}
