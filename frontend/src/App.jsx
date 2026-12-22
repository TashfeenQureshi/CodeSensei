import { useEffect, useState } from 'react'
import { checkHealth } from './services/api'
import CodeEditor from './components/editor/CodeEditor'

const SAMPLE = `def divide(a, b):
    return a / b

print(divide(10, 0))
`

export default function App() {
  const [code, setCode] = useState(SAMPLE)
  const [backend, setBackend] = useState('checking')

  useEffect(() => {
    checkHealth()
      .then(() => setBackend('online'))
      .catch(() => setBackend('offline'))
  }, [])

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
            <button disabled className="px-4 py-2 rounded bg-emerald-600 opacity-50">
              Review code
            </button>
            <button disabled className="px-4 py-2 rounded bg-slate-600 opacity-50">
              Generate tests
            </button>
            <span className="self-center text-xs text-slate-500">Not connected yet</span>
          </div>
        </main>
      </div>
    </div>
  )
}
