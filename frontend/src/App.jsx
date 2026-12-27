import { useEffect, useState } from 'react'
import CodeEditor from './components/editor/CodeEditor'
import ReviewPanel from './components/review/ReviewPanel'
import TestPanel from './components/review/TestPanel'
import GitHubImport from './components/github/GitHubImport'
import HistoryList from './components/review/HistoryList'
import ComparePanel from './components/review/ComparePanel'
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

export default function App() {
  const [code, setCode] = useState(SAMPLE)
  const [backend, setBackend] = useState('checking')
  const [tab, setTab] = useState('review')
  const [source, setSource] = useState(null)
  const [history, setHistory] = useState([])
  const [selectedIds, setSelectedIds] = useState([])
  const [compareLoading, setCompareLoading] = useState(false)
  const [compareError, setCompareError] = useState(null)
  const [compareResult, setCompareResult] = useState(null)

  const [reviewLoading, setReviewLoading] = useState(false)
  const [reviewError, setReviewError] = useState(null)
  const [reviewResult, setReviewResult] = useState(null)

  const [testLoading, setTestLoading] = useState(false)
  const [testError, setTestError] = useState(null)
  const [testResult, setTestResult] = useState(null)

  const busy = reviewLoading || testLoading

  useEffect(() => {
    listReviews().then(setHistory).catch(() => {})
  }, [])

  useEffect(() => {
    checkHealth()
      .then(() => setBackend('online'))
      .catch(() => setBackend('offline'))
  }, [])

  async function handleReview() {
    setTab('review')
    setReviewLoading(true)
    setReviewError(null)
    setReviewResult(null)
    try {
      const label = source ? `${source.owner}/${source.repo}@${source.branch}:${source.path}` : undefined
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

  function refreshHistory() {
    listReviews().then(setHistory).catch(() => {})
  }

  async function handleOpenReview(id) {
    setTab('review')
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

  const tabClass = (name) =>
    `px-4 py-2 text-sm ${
      tab === name
        ? 'border-b-2 border-emerald-400 text-slate-100'
        : 'text-slate-400 hover:text-slate-200'
    }`

  return (
    <div className="h-screen flex flex-col bg-slate-900 text-slate-100">
      <header className="px-4 py-3 border-b border-slate-700 font-bold text-emerald-400">
        CodeSensei
        <span className="ml-4 text-xs font-normal text-slate-400">Backend: {backend}</span>
      </header>
      <div className="flex flex-1 min-h-0">
        <aside className="w-72 shrink-0 overflow-y-auto border-r border-slate-700 p-3 text-sm text-slate-400">
          <div className="mb-2 text-slate-100">Editor</div>
          <GitHubImport onImport={handleImport} />
          <HistoryList
            reviews={history}
            onOpen={handleOpenReview}
            selectedIds={selectedIds}
            onToggle={handleToggleSelect}
            onCompare={handleCompare}
          />
        </aside>
        <main className="flex-1 flex flex-col min-w-0">
          {source && (
            <div className="truncate border-b border-slate-700 px-3 py-1 text-xs text-slate-400">
              Imported: {source.owner}/{source.repo} @ {source.branch} : {source.path} (rev {source.sha.slice(0, 7)})
            </div>
          )}
          <div className="flex-1 min-h-0">
            <CodeEditor value={code} onChange={setCode} />
          </div>
          <div className="flex gap-3 p-3 border-t border-slate-700">
            <button
              onClick={handleReview}
              disabled={busy}
              className="px-4 py-2 rounded bg-emerald-600 disabled:opacity-50"
            >
              {reviewLoading ? 'Reviewing...' : 'Review code'}
            </button>
            <button
              onClick={handleGenerateTests}
              disabled={busy}
              className="px-4 py-2 rounded bg-slate-600 disabled:opacity-50"
            >
              {testLoading ? 'Generating...' : 'Generate tests'}
            </button>
          </div>
        </main>
        <section className="w-96 border-l border-slate-700 flex flex-col min-h-0">
          <div className="flex border-b border-slate-700">
            <button onClick={() => setTab('review')} className={tabClass('review')}>
              Review
            </button>
            <button onClick={() => setTab('tests')} className={tabClass('tests')}>
              Tests
            </button>
            <button onClick={() => setTab('compare')} className={tabClass('compare')}>
              Compare
            </button>
          </div>
          <div className="flex-1 overflow-y-auto">
            {tab === 'review' && (
              <ReviewPanel loading={reviewLoading} error={reviewError} result={reviewResult} />
            )}
            {tab === 'tests' && (
              <TestPanel loading={testLoading} error={testError} result={testResult} />
            )}
            {tab === 'compare' && (
              <ComparePanel loading={compareLoading} error={compareError} result={compareResult} />
            )}
          </div>
        </section>
      </div>
    </div>
  )
}
