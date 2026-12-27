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

export default function CodeEditor({ value, onChange }) {
  return (
    <Editor
      height="100%"
      language="python"
      theme={THEME}
      value={value}
      onChange={(v) => onChange(v ?? '')}
      beforeMount={defineTheme}
      onMount={(editor, monaco) => {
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
        scrollBeyondLastLine: false,
        automaticLayout: true,
      }}
    />
  )
}
