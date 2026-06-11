import React from 'react';
import Editor from '@monaco-editor/react';

/**
 * SQL Code Editor wrapping Monaco Editor (@monaco-editor/react).
 * Supports controlled/uncontrolled value models, read-only switches,
 * automatic layout options, and dynamic custom autocompletion injections for schema metadata.
 */
export default function SQLEditor({
  value,
  onChange,
  readOnly = false,
  height = '300px',
  placeholder = '-- Write your SQL query here\nSELECT * FROM employees LIMIT 5;',
  schema,
  onMount,
}) {
  const handleEditorChange = (val) => {
    if (onChange) {
      onChange(val || '');
    }
  };

  const handleEditorDidMount = (editor, monaco) => {
    if (onMount) {
      onMount(editor, monaco);
    }

    // Register dynamic autocompletion items based on schema metadata
    if (schema && monaco) {
      const disposeCompletion = monaco.languages.registerCompletionItemProvider('sql', {
        provideCompletionItems: (model, position) => {
          const word = model.getWordUntilPosition(position);
          const range = {
            startLineNumber: position.lineNumber,
            endLineNumber: position.lineNumber,
            startColumn: word.startColumn,
            endColumn: word.endColumn,
          };

          const suggestions = [];

          // Add tables metadata
          schema.forEach((table) => {
            suggestions.push({
              label: table.table_name,
              kind: monaco.languages.CompletionItemKind.Class,
              documentation: `Table with columns: ${table.columns.map(c => c.name).join(', ')}`,
              insertText: table.table_name,
              range,
            });

            // Add columns metadata
            table.columns.forEach((column) => {
              suggestions.push({
                label: column.name,
                kind: monaco.languages.CompletionItemKind.Field,
                documentation: `Column of type ${column.type} inside table ${table.table_name}`,
                insertText: column.name,
                range,
              });
            });
          });

          return { suggestions };
        },
      });

      // Dispose autocompletion trigger on unmount
      editor.onDidDispose(() => {
        disposeCompletion.dispose();
      });
    }
  };

  return (
    <div className="border border-zinc-800 rounded-lg overflow-hidden bg-zinc-950">
      <Editor
        height={height}
        defaultLanguage="sql"
        language="sql"
        theme="vs-dark"
        value={value || placeholder}
        onChange={handleEditorChange}
        onMount={handleEditorDidMount}
        options={{
          readOnly,
          minimap: { enabled: false },
          fontSize: 14,
          lineNumbers: 'on',
          automaticLayout: true,
          scrollBeyondLastLine: false,
          wordWrap: 'on',
          padding: { top: 12, bottom: 12 },
        }}
      />
    </div>
  );
}
