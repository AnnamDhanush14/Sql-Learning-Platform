import React, { useRef, useEffect, useState } from 'react';
import MessageBubble from './MessageBubble';
import Button from '../ui/Button';
import Spinner from '../ui/Spinner';

/**
 * ChatWindow — Full AI Tutor conversation interface.
 * Renders a scrollable message thread, typing indicator, and rich input footer.
 * Props:
 *   conversationId  - active session ID
 *   messages        - Array<{ role, content, created_at }>
 *   onSendMessage   - (text: string) => void
 *   isPending       - boolean (streaming/loading state)
 *   onClearSession  - optional callback to start a new session
 */
export default function ChatWindow({
  conversationId,
  messages = [],
  onSendMessage,
  isPending = false,
  onClearSession,
}) {
  const [inputValue, setInputValue] = useState('');
  const [isFocused, setIsFocused] = useState(false);
  const bottomRef = useRef(null);
  const textareaRef = useRef(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isPending]);

  const handleSend = () => {
    const text = inputValue.trim();
    if (!text || isPending) return;
    onSendMessage?.(text);
    setInputValue('');
    textareaRef.current?.focus();
  };

  const handleKeyDown = (e) => {
    // Send on Enter (not Shift+Enter)
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Auto-resize textarea
  const handleInput = (e) => {
    const ta = e.target;
    ta.style.height = 'auto';
    ta.style.height = `${Math.min(ta.scrollHeight, 160)}px`;
    setInputValue(ta.value);
  };

  return (
    <div className="flex flex-col h-full bg-zinc-950 rounded-xl border border-zinc-800/60 overflow-hidden">
      {/* Chat Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-zinc-800/60 bg-zinc-900/50 backdrop-blur-sm">
        <div className="flex items-center gap-3">
          <div className="relative">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-violet-500 to-purple-700 flex items-center justify-center shadow-lg shadow-purple-900/40">
              <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17H3a2 2 0 01-2-2V5a2 2 0 012-2h14a2 2 0 012 2v10a2 2 0 01-2 2h-2" />
              </svg>
            </div>
            <span className="absolute -bottom-0.5 -right-0.5 w-2.5 h-2.5 rounded-full bg-emerald-400 border-2 border-zinc-900" />
          </div>
          <div>
            <p className="text-sm font-semibold text-zinc-100 font-display">SQL Tutor</p>
            <p className="text-xs text-violet-400">Socratic AI · Always guiding, never telling</p>
          </div>
        </div>
        {onClearSession && (
          <button
            onClick={onClearSession}
            className="text-zinc-500 hover:text-zinc-300 transition-colors p-1.5 rounded-lg hover:bg-zinc-800"
            title="Start new session"
          >
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
          </button>
        )}
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-4 py-5 space-y-4 scrollbar-thin scrollbar-thumb-zinc-700 scrollbar-track-transparent">
        {messages.length === 0 ? (
          <EmptyState />
        ) : (
          <>
            {messages.map((msg, idx) => (
              <MessageBubble key={msg.id || idx} message={msg} />
            ))}
            {isPending && <TypingIndicator />}
          </>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input Footer */}
      <div className={`
        px-4 py-3 border-t bg-zinc-900/50 backdrop-blur-sm transition-colors
        ${isFocused ? 'border-violet-700/60' : 'border-zinc-800/60'}
      `}>
        {conversationId && (
          <p className="text-[10px] text-zinc-600 mb-2">Session: {conversationId.slice(0, 8)}…</p>
        )}
        <div className={`
          flex items-end gap-2 bg-zinc-800/60 rounded-xl border transition-colors px-3 py-2
          ${isFocused ? 'border-violet-600/60' : 'border-zinc-700/50'}
        `}>
          <textarea
            ref={textareaRef}
            value={inputValue}
            onChange={handleInput}
            onKeyDown={handleKeyDown}
            onFocus={() => setIsFocused(true)}
            onBlur={() => setIsFocused(false)}
            placeholder="Ask me anything about SQL… (Shift+Enter for newline)"
            rows={1}
            className="flex-1 bg-transparent text-sm text-zinc-200 placeholder-zinc-500 resize-none outline-none min-h-[24px] max-h-[160px] leading-6 py-0.5"
            style={{ height: 'auto' }}
          />
          <button
            onClick={handleSend}
            disabled={!inputValue.trim() || isPending}
            className="flex-shrink-0 w-8 h-8 flex items-center justify-center rounded-lg bg-violet-600 hover:bg-violet-500 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            aria-label="Send message"
          >
            {isPending ? (
              <Spinner size="sm" className="text-white" />
            ) : (
              <svg className="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
              </svg>
            )}
          </button>
        </div>
        <p className="text-[10px] text-zinc-600 mt-1.5 text-center">
          Enter to send · Shift+Enter for new line · The tutor guides, not answers directly
        </p>
      </div>
    </div>
  );
}

function TypingIndicator() {
  return (
    <div className="flex items-end gap-2.5 justify-start">
      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gradient-to-br from-violet-500 to-purple-700 flex items-center justify-center">
        <svg className="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17H3a2 2 0 01-2-2V5a2 2 0 012-2h14a2 2 0 012 2v10a2 2 0 01-2 2h-2" />
        </svg>
      </div>
      <div className="rounded-2xl rounded-tl-sm bg-gradient-to-br from-violet-900/60 to-purple-900/40 border border-violet-700/40 px-4 py-3">
        <div className="flex gap-1 items-center h-5">
          {[0, 1, 2].map((i) => (
            <span
              key={i}
              className="w-2 h-2 rounded-full bg-violet-400 animate-bounce"
              style={{ animationDelay: `${i * 0.15}s` }}
            />
          ))}
        </div>
      </div>
    </div>
  );
}

function EmptyState() {
  return (
    <div className="flex flex-col items-center justify-center h-full text-center py-12 px-6">
      <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-violet-500/20 to-purple-700/20 border border-violet-700/30 flex items-center justify-center mb-4">
        <svg className="w-8 h-8 text-violet-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
        </svg>
      </div>
      <h3 className="text-sm font-semibold text-zinc-300 mb-1 font-display">Start a Conversation</h3>
      <p className="text-xs text-zinc-500 max-w-xs leading-relaxed">
        Ask me about SQL concepts, request hints on your current level, or share a query you're struggling with.
      </p>
      <div className="mt-4 flex flex-wrap justify-center gap-2">
        {['How do JOINs work?', 'Explain GROUP BY', 'Help with subqueries'].map((prompt) => (
          <span key={prompt} className="text-xs px-2.5 py-1.5 rounded-lg bg-violet-900/30 border border-violet-700/40 text-violet-300 cursor-default">
            {prompt}
          </span>
        ))}
      </div>
    </div>
  );
}
