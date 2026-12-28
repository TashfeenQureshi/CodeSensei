import { useEffect, useRef, useState } from 'react'
import Editor from '@monaco-editor/react'

const THEME = 'codesensei-dark'

function defineTheme(monaco) {
  monaco.editor.defineTheme(THEME, {
    base: 'vs-dark',
    inherit: true,
    rules: [],
    colors: {
      'editor.background': '#0d0e14',
      'editorGutter.background': '#0d0e14',
      'editor.lineHighlightBackground': '#181a25',
      'editorLineNumber.foreground': '#565a70',
      'editorLineNumber.activeForeground': '#9a9eb3',
      'editorCursor.foreground': '#a291fb',
      'editor.selectionBackground': '#43339a99',
    },
  })
}

function toDecoration(monaco, finding, lastLine) {
  const line = Math.min(Math.max(finding.line, 1), lastLine)
  return {
    range: new monaco.Range(line, 1, line, 1),
    options: {
      isWholeLine: true,
      className: `finding-line finding-line-${finding.severity}`,
      glyphMarginClassName: `finding-glyph finding-glyph-${finding.severity}`,
      glyphMarginHoverMessage: { value: `${finding.severity}: ${finding.title}` },
      hoverMessage: [
        { value: `**${finding.title}** (${finding.severity}, ${finding.category})` },
        { value: finding.explanation },
        { value: `Fix: ${finding.suggestion}` },
      ],
    },
  }
}

export default function CodeEditor({ value, onChange, findings }) {
  const editorRef = useRef(null)
  const monacoRef = useRef(null)
  const decorationIds = useRef([])
  const [ready, setReady] = useState(false)

  useEffect(() => {
    const editor = editorRef.current
    const monaco = monacoRef.current
    const model = editor?.getModel()
    if (!ready || !monaco || !model) return
    const lastLine = model.getLineCount()
    const next = (findings || []).map((f) => toDecoration(monaco, f, lastLine))
    decorationIds.current = editor.deltaDecorations(decorationIds.current, next)
  }, [findings, ready])

  return (
    <Editor
      height="100%"
      language="python"
      theme={THEME}
      value={value}
      onChange={(v) => onChange(v ?? '')}
      beforeMount={defineTheme}
      onMount={(editor, monaco) => {
        editorRef.current = editor
        monacoRef.current = monaco
        setReady(true)
        document.fonts?.ready.then(() => monaco.editor.remeasureFonts?.())
      }}
      options={{
        minimap: { enabled: false },
        fontSize: 14,
        fontFamily:
          "'JetBrains Mono Variable', ui-monospace, Menlo, Consolas, monospace",
        fontLigatures: true,
        lineHeight: 22,
        padding: { top: 12, bottom: 12 },
        glyphMargin: true,
        scrollBeyondLastLine: false,
        automaticLayout: true,
      }}
    />
  )
}
