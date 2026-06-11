import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { PATHS } from '../routes/paths';

const MOCK_SQL_DEMO = `-- Try it! Type your own query below
SELECT player_name, level, xp_points
FROM players
WHERE level > 5
ORDER BY xp_points DESC
LIMIT 10;`;

const MOCK_RESULT = [
  { player_name: 'darkQuery42', level: 18, xp_points: 14520 },
  { player_name: 'sqlNinja', level: 15, xp_points: 12380 },
  { player_name: 'ByteWitch', level: 13, xp_points: 10050 },
  { player_name: 'Codex_7', level: 11, xp_points: 8741 },
  { player_name: 'NullPointer', level: 9, xp_points: 7100 },
];

const FEATURES = [
  {
    icon: '⚡',
    title: 'Interactive SQL Sandbox',
    description: 'Write, execute, and debug real SQL queries with instant feedback in a live database environment.',
    color: 'from-amber-500/20 to-yellow-500/10 border-amber-500/30',
    textColor: 'text-amber-400',
  },
  {
    icon: '🤖',
    title: 'Socratic AI Tutor',
    description: 'Our AI guides you to discover answers yourself through questions — not by just giving you the answer.',
    color: 'from-violet-500/20 to-purple-500/10 border-violet-500/30',
    textColor: 'text-violet-400',
  },
  {
    icon: '🏆',
    title: 'Gamified Progression',
    description: 'Earn XP, unlock achievements, maintain streaks, and climb leaderboards as you master SQL.',
    color: 'from-emerald-500/20 to-teal-500/10 border-emerald-500/30',
    textColor: 'text-emerald-400',
  },
];

const STATS = [
  { value: '100+', label: 'SQL Challenges' },
  { value: '10', label: 'Difficulty Arcs' },
  { value: '3-Tier', label: 'Hint System' },
  { value: '∞', label: 'Practice Runs' },
];

export default function LandingPage() {
  const navigate = useNavigate();
  const [sqlInput, setSqlInput] = useState(MOCK_SQL_DEMO);
  const [showResult, setShowResult] = useState(false);
  const [isRunning, setIsRunning] = useState(false);
  const [heroVisible, setHeroVisible] = useState(false);
  const heroRef = useRef(null);

  useEffect(() => {
    const timer = setTimeout(() => setHeroVisible(true), 100);
    return () => clearTimeout(timer);
  }, []);

  const handleRun = () => {
    setIsRunning(true);
    setShowResult(false);
    setTimeout(() => {
      setIsRunning(false);
      setShowResult(true);
    }, 800);
  };

  return (
    <div className="min-h-screen bg-zinc-950 text-white overflow-x-hidden">
      {/* Gradient background orbs */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden">
        <div className="absolute top-[-20%] left-[-10%] w-[600px] h-[600px] rounded-full bg-emerald-500/5 blur-3xl" />
        <div className="absolute top-[20%] right-[-15%] w-[500px] h-[500px] rounded-full bg-violet-500/5 blur-3xl" />
        <div className="absolute bottom-[10%] left-[20%] w-[400px] h-[400px] rounded-full bg-amber-500/5 blur-3xl" />
      </div>

      {/* Navbar */}
      <nav className="fixed top-0 left-0 right-0 z-50 border-b border-zinc-800/50 bg-zinc-950/80 backdrop-blur-xl">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-emerald-400 to-teal-600 flex items-center justify-center">
              <span className="text-white font-bold text-sm font-mono">{'>'}_</span>
            </div>
            <span className="font-display font-bold text-lg text-zinc-100">SQLQuest</span>
          </div>
          <div className="flex items-center gap-3">
            <button
              id="landing-login-btn"
              onClick={() => navigate(PATHS.login)}
              className="px-4 py-1.5 text-sm text-zinc-300 hover:text-white border border-zinc-700 hover:border-zinc-500 rounded-lg transition-colors"
            >
              Log in
            </button>
            <button
              id="landing-register-btn"
              onClick={() => navigate(PATHS.register)}
              className="px-4 py-1.5 text-sm font-medium text-white bg-brand-emerald hover:bg-emerald-600 rounded-lg transition-colors"
            >
              Get Started Free
            </button>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative pt-32 pb-20 px-4 sm:px-6 max-w-6xl mx-auto" ref={heroRef}>
        <div className={`transition-all duration-700 ${heroVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'}`}>
          {/* Badge */}
          <div className="flex justify-center mb-6">
            <span className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-medium">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
              100 Levels · 10 Arcs · Infinite Practice
            </span>
          </div>

          {/* Headline */}
          <h1 className="text-center text-4xl sm:text-5xl md:text-6xl font-display font-bold leading-tight mb-6">
            Master SQL Through
            <br />
            <span className="bg-gradient-to-r from-emerald-400 via-teal-400 to-cyan-400 bg-clip-text text-transparent">
              Play, Not Pain
            </span>
          </h1>

          <p className="text-center text-zinc-400 text-lg max-w-2xl mx-auto mb-10 leading-relaxed">
            A gamified SQL learning platform where you solve real database challenges, get Socratic AI guidance, 
            earn XP, and compete on leaderboards — all while becoming a true SQL master.
          </p>

          {/* CTA Buttons */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center mb-16">
            <button
              id="hero-start-btn"
              onClick={() => navigate(PATHS.register)}
              className="px-8 py-3.5 bg-brand-emerald hover:bg-emerald-600 text-white font-semibold rounded-xl transition-all duration-200 shadow-lg shadow-emerald-900/30 hover:shadow-emerald-900/50 hover:-translate-y-0.5"
            >
              Start Learning Free →
            </button>
            <button
              id="hero-login-btn"
              onClick={() => navigate(PATHS.login)}
              className="px-8 py-3.5 border border-zinc-700 hover:border-zinc-500 text-zinc-300 hover:text-white font-semibold rounded-xl transition-all duration-200 hover:-translate-y-0.5"
            >
              I have an account
            </button>
          </div>

          {/* Stats row */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-16">
            {STATS.map(({ value, label }) => (
              <div key={label} className="text-center p-4 rounded-xl bg-zinc-900/50 border border-zinc-800/60">
                <p className="text-2xl font-bold font-display text-emerald-400">{value}</p>
                <p className="text-xs text-zinc-500 mt-1">{label}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Live SQL Demo */}
        <div className={`transition-all duration-700 delay-200 ${heroVisible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'}`}>
          <div className="rounded-2xl border border-zinc-800/60 bg-zinc-900/50 backdrop-blur-sm overflow-hidden shadow-2xl shadow-black/40">
            {/* Terminal header */}
            <div className="flex items-center gap-2 px-4 py-3 border-b border-zinc-800/60 bg-zinc-950/50">
              <div className="flex gap-1.5">
                <div className="w-3 h-3 rounded-full bg-red-500/70" />
                <div className="w-3 h-3 rounded-full bg-amber-500/70" />
                <div className="w-3 h-3 rounded-full bg-emerald-500/70" />
              </div>
              <span className="text-xs text-zinc-500 ml-2 font-mono">SQLQuest Interactive Demo</span>
              <div className="ml-auto flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                <span className="text-xs text-zinc-500">Live</span>
              </div>
            </div>

            <div className="grid md:grid-cols-2 gap-0 divide-y md:divide-y-0 md:divide-x divide-zinc-800/60">
              {/* SQL Editor side */}
              <div className="p-4">
                <p className="text-xs text-zinc-500 font-mono mb-2">-- SQL Editor</p>
                <textarea
                  id="landing-sql-demo"
                  value={sqlInput}
                  onChange={(e) => setSqlInput(e.target.value)}
                  className="w-full h-40 bg-zinc-950/80 rounded-lg p-3 text-sm font-mono text-emerald-300 border border-zinc-800 resize-none outline-none focus:border-emerald-700/60 transition-colors"
                  spellCheck={false}
                />
                <div className="mt-3 flex items-center gap-3">
                  <button
                    id="landing-run-btn"
                    onClick={handleRun}
                    disabled={isRunning}
                    className="flex items-center gap-2 px-4 py-2 bg-brand-emerald hover:bg-emerald-600 disabled:opacity-60 text-white text-sm font-medium rounded-lg transition-colors"
                  >
                    {isRunning ? (
                      <>
                        <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                        </svg>
                        Running…
                      </>
                    ) : (
                      <>▶ Run Query</>
                    )}
                  </button>
                  <span className="text-xs text-zinc-600">Shift+Enter to run</span>
                </div>
              </div>

              {/* Results side */}
              <div className="p-4">
                <p className="text-xs text-zinc-500 font-mono mb-2">-- Results ({showResult ? `${MOCK_RESULT.length} rows` : '0 rows'})</p>
                {showResult ? (
                  <div className="overflow-x-auto rounded-lg border border-zinc-800">
                    <table className="w-full text-xs font-mono">
                      <thead className="bg-zinc-800/60">
                        <tr>
                          {Object.keys(MOCK_RESULT[0]).map((col) => (
                            <th key={col} className="px-3 py-2 text-left text-zinc-400 font-semibold">{col}</th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {MOCK_RESULT.map((row, i) => (
                          <tr key={i} className={`border-t border-zinc-800/60 ${i % 2 === 0 ? '' : 'bg-zinc-900/30'}`}>
                            {Object.values(row).map((val, j) => (
                              <td key={j} className="px-3 py-1.5 text-zinc-300">{String(val)}</td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div className="h-40 flex items-center justify-center rounded-lg border border-dashed border-zinc-800">
                    <p className="text-xs text-zinc-600">Run a query to see results here</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 px-4 sm:px-6 max-w-6xl mx-auto">
        <h2 className="text-center text-3xl font-display font-bold text-zinc-100 mb-3">
          Everything you need to go from zero to SQL hero
        </h2>
        <p className="text-center text-zinc-500 mb-12 max-w-xl mx-auto">
          Built for developers, analysts, and data enthusiasts who learn best by doing.
        </p>
        <div className="grid md:grid-cols-3 gap-6">
          {FEATURES.map((f) => (
            <div
              key={f.title}
              className={`p-6 rounded-2xl border bg-gradient-to-br ${f.color} backdrop-blur-sm hover:-translate-y-1 transition-transform duration-200`}
            >
              <div className="text-3xl mb-4">{f.icon}</div>
              <h3 className={`font-display font-semibold text-lg mb-2 ${f.textColor}`}>{f.title}</h3>
              <p className="text-sm text-zinc-400 leading-relaxed">{f.description}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA Bottom */}
      <section className="py-20 px-4 sm:px-6">
        <div className="max-w-2xl mx-auto text-center">
          <div className="p-10 rounded-3xl bg-gradient-to-br from-emerald-900/30 to-teal-900/20 border border-emerald-700/30">
            <h2 className="text-3xl font-display font-bold text-zinc-100 mb-4">
              Ready to level up your SQL?
            </h2>
            <p className="text-zinc-400 mb-8">Join thousands learning SQL the fun way — no boring textbooks, just real challenges.</p>
            <button
              id="bottom-cta-btn"
              onClick={() => navigate(PATHS.register)}
              className="px-10 py-4 bg-brand-emerald hover:bg-emerald-600 text-white font-bold text-lg rounded-xl transition-all shadow-lg shadow-emerald-900/30 hover:shadow-emerald-900/50 hover:-translate-y-0.5"
            >
              Start Your Journey →
            </button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 border-t border-zinc-800/60 text-center">
        <p className="text-xs text-zinc-600">© 2025 SQLQuest · Built for SQL learners everywhere</p>
      </footer>
    </div>
  );
}
