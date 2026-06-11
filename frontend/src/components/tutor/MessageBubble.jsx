import React from 'react';

/**
 * MessageBubble — Renders a single chat message bubble.
 * AI messages: glowing purple card on the left.
 * User messages: obsidian card on the right.
 * Supports inline code blocks and SQL highlighting.
 */
export default function MessageBubble({ message }) {
  const { role, content, created_at } = message;
  const isAssistant = role === 'assistant';

  const formattedTime = created_at
    ? new Date(created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    : '';

  /**
   * Very lightweight markdown renderer:
   * - ```sql ... ``` → dark code block
   * - `code` → inline code span
   * - **bold** → <strong>
   */
  const renderContent = (text) => {
    const parts = text.split(/(```[\s\S]*?```|`[^`]+`)/g);
    return parts.map((part, i) => {
      if (part.startsWith('```') && part.endsWith('```')) {
        const inner = part.slice(3, -3).replace(/^sql\n?/i, '');
        return (
          <pre
            key={i}
            className="mt-2 mb-1 overflow-x-auto rounded-md bg-zinc-950 border border-zinc-700/60 p-3 text-xs font-mono text-emerald-400 leading-relaxed"
          >
            <code>{inner.trim()}</code>
          </pre>
        );
      }
      if (part.startsWith('`') && part.endsWith('`')) {
        return (
          <code key={i} className="px-1.5 py-0.5 rounded bg-zinc-800 text-emerald-300 text-xs font-mono">
            {part.slice(1, -1)}
          </code>
        );
      }
      // Handle **bold**
      const boldParts = part.split(/(\*\*[^*]+\*\*)/g);
      return boldParts.map((bp, bi) => {
        if (bp.startsWith('**') && bp.endsWith('**')) {
          return <strong key={`${i}-${bi}`} className="font-semibold text-white">{bp.slice(2, -2)}</strong>;
        }
        return <span key={`${i}-${bi}`}>{bp}</span>;
      });
    });
  };

  return (
    <div className={`flex items-end gap-2.5 ${isAssistant ? 'justify-start' : 'justify-end'}`}>
      {/* Avatar — assistant side */}
      {isAssistant && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gradient-to-br from-violet-500 to-purple-700 flex items-center justify-center shadow-lg shadow-purple-900/30">
          <svg className="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17H3a2 2 0 01-2-2V5a2 2 0 012-2h14a2 2 0 012 2v10a2 2 0 01-2 2h-2" />
          </svg>
        </div>
      )}

      {/* Bubble */}
      <div className={`max-w-[75%] group`}>
        <div
          className={`
            rounded-2xl px-4 py-3 text-sm leading-relaxed shadow-md
            ${isAssistant
              ? 'rounded-tl-sm bg-gradient-to-br from-violet-900/60 to-purple-900/40 border border-violet-700/40 text-zinc-100 shadow-purple-900/20'
              : 'rounded-tr-sm bg-zinc-800 border border-zinc-700/50 text-zinc-200'
            }
          `}
        >
          <div className="whitespace-pre-wrap break-words">
            {renderContent(content)}
          </div>
        </div>
        {formattedTime && (
          <p className={`mt-1 text-[10px] text-zinc-600 ${isAssistant ? 'text-left pl-1' : 'text-right pr-1'}`}>
            {formattedTime}
          </p>
        )}
      </div>

      {/* Avatar — user side */}
      {!isAssistant && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center shadow-lg shadow-emerald-900/30">
          <svg className="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
          </svg>
        </div>
      )}
    </div>
  );
}
