import React, { useState, useCallback } from 'react';
import ChatWindow from '../components/tutor/ChatWindow';
import { useTutorSession, usePostMessage, useTriggerAnalysis } from '../hooks/tutor/useTutor';

const SUGGESTED_TOPICS = [
  { icon: '🔗', label: 'JOINs Explained', prompt: 'Can you help me understand how SQL JOINs work and when to use each type?' },
  { icon: '📊', label: 'GROUP BY', prompt: 'I\'m confused about GROUP BY and HAVING clauses. Can you guide me through them?' },
  { icon: '🔄', label: 'Subqueries', prompt: 'Help me understand when to use a subquery versus a JOIN in SQL.' },
  { icon: '⚡', label: 'Query Optimization', prompt: 'How can I write more efficient SQL queries? What are common performance pitfalls?' },
  { icon: '🏷️', label: 'Window Functions', prompt: 'Can you explain SQL window functions like RANK(), ROW_NUMBER(), and LAG()?' },
  { icon: '🎯', label: 'Index Strategy', prompt: 'When should I use database indexes and how do they affect query performance?' },
];

export default function AITutor() {
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([]);

  const sessionMutation = useTutorSession();
  const messageMutation = usePostMessage();

  const ensureSession = useCallback(async () => {
    if (sessionId) return sessionId;
    const res = await sessionMutation.mutateAsync({});
    const id = res.session_id || res.id;
    setSessionId(id);
    return id;
  }, [sessionId, sessionMutation]);

  const handleSendMessage = useCallback(async (text) => {
    // Optimistically add user message
    const userMsg = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: text,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMsg]);

    try {
      const sid = await ensureSession();
      const res = await messageMutation.mutateAsync({ session_id: sid, message: text });
      const assistantMsg = {
        id: `ai-${Date.now()}`,
        role: 'assistant',
        content: res.response || res.message || res.content || 'I\'m processing your question…',
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      const errMsg = {
        id: `err-${Date.now()}`,
        role: 'assistant',
        content: 'I encountered an issue responding. Please try again.',
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errMsg]);
    }
  }, [ensureSession, messageMutation]);

  const handleSuggestedTopic = (prompt) => handleSendMessage(prompt);

  const handleClearSession = () => {
    setSessionId(null);
    setMessages([]);
  };

  const isPending = messageMutation.isPending || sessionMutation.isPending;

  return (
    <div className="max-w-6xl mx-auto h-full">
      <div className="grid lg:grid-cols-[260px_1fr] gap-6 h-[calc(100vh-180px)] min-h-[500px]">
        {/* Left: Sidebar with suggestions and session history */}
        <div className="flex flex-col gap-4 overflow-y-auto scrollbar-thin scrollbar-thumb-zinc-700 pr-1">
          {/* Header */}
          <div>
            <h1 className="text-2xl font-display font-bold text-zinc-100">AI SQL Tutor</h1>
            <p className="text-sm text-zinc-500 mt-1">Socratic guidance · Never just gives answers</p>
          </div>

          {/* Tutor info card */}
          <div className="p-4 rounded-xl bg-gradient-to-br from-violet-900/30 to-purple-900/20 border border-violet-700/30">
            <div className="flex items-center gap-2 mb-2">
              <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-violet-500 to-purple-700 flex items-center justify-center text-sm">
                🤖
              </div>
              <div>
                <p className="text-sm font-semibold text-zinc-200">SQL Tutor</p>
                <p className="text-xs text-violet-400">Powered by local AI</p>
              </div>
            </div>
            <p className="text-xs text-zinc-400 leading-relaxed">
              I guide you to discover answers through thoughtful questions — the Socratic method helps knowledge stick.
            </p>
          </div>

          {/* Suggested topics */}
          <div>
            <h3 className="text-xs font-semibold text-zinc-500 uppercase tracking-wider mb-3">Explore Topics</h3>
            <div className="space-y-1">
              {SUGGESTED_TOPICS.map((t) => (
                <button
                  key={t.label}
                  onClick={() => handleSuggestedTopic(t.prompt)}
                  disabled={isPending}
                  className="w-full flex items-center gap-2.5 px-3 py-2.5 rounded-lg bg-zinc-900/60 border border-zinc-800/60 hover:border-violet-700/40 hover:bg-violet-900/10 transition-all text-left group disabled:opacity-50"
                >
                  <span className="text-base">{t.icon}</span>
                  <span className="text-sm text-zinc-400 group-hover:text-zinc-200 transition-colors">{t.label}</span>
                  <svg className="ml-auto w-3 h-3 text-zinc-700 group-hover:text-violet-400 transition-colors" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                  </svg>
                </button>
              ))}
            </div>
          </div>

          {/* Session status */}
          {sessionId && (
            <div className="p-3 rounded-xl bg-zinc-900/60 border border-zinc-800/60">
              <p className="text-xs text-zinc-500 mb-1">Active Session</p>
              <p className="text-xs font-mono text-zinc-600">{sessionId.slice(0, 16)}…</p>
            </div>
          )}
        </div>

        {/* Right: Chat Window */}
        <div className="min-h-0 h-full">
          <ChatWindow
            conversationId={sessionId}
            messages={messages}
            onSendMessage={handleSendMessage}
            isPending={isPending}
            onClearSession={handleClearSession}
          />
        </div>
      </div>
    </div>
  );
}
