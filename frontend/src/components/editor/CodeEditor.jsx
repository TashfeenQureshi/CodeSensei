import Editor from '@monaco-editor/react'

export default function CodeEditor({ value, onChange }) {
  return (
    <Editor
      height="100%"
      language="python"
      theme="vs-dark"
      value={value}
      onChange={(v) => onChange(v ?? '')}
      options={{ minimap: { enabled: false }, fontSize: 14, automaticLayout: true }}
    />
  )
}
