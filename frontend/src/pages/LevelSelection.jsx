import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useLevels, useArcs } from '../hooks/levels/useLevels';
import { useProgress } from '../hooks/progress/useProgress';
import { PATHS } from '../routes/paths';
import LevelCard from '../components/gamification/LevelCard';
import { SectionLoader } from '../components/ui/PageLoader';

const DIFFICULTY_COLORS = {
  beginner: 'text-emerald-400',
  intermediate: 'text-amber-400',
  advanced: 'text-orange-400',
  expert: 'text-red-400',
};

function ArcSection({ arc, levels, unlockedMap, completedSet, onSelect }) {
  return (
    <div className="mb-12">
      {/* Arc header */}
      <div className="flex items-center gap-4 mb-6">
        <div className="h-px flex-1 bg-gradient-to-r from-transparent to-zinc-700" />
        <div className="px-4 py-2 rounded-xl bg-zinc-900 border border-zinc-700/60">
          <p className="text-xs text-zinc-500 uppercase tracking-widest mb-0.5">{arc.difficulty || 'Arc'}</p>
          <h2 className="font-display font-bold text-zinc-100 text-center">{arc.name}</h2>
        </div>
        <div className="h-px flex-1 bg-gradient-to-l from-transparent to-zinc-700" />
      </div>

      {/* Levels grid */}
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
        {levels.map((level) => {
          const isCompleted = completedSet?.has(level.id);
          const isUnlocked = unlockedMap?.[level.id] || level.is_unlocked;
          const status = isCompleted ? 'completed' : isUnlocked ? 'unlocked' : 'locked';
          return (
            <LevelCard
              key={level.id}
              id={level.id}
              title={level.title}
              status={status}
              difficulty={level.difficulty || 'beginner'}
              isBoss={level.is_boss || false}
              onSelect={onSelect}
            />
          );
        })}
      </div>
    </div>
  );
}

export default function LevelSelection() {
  const navigate = useNavigate();
  const { data: arcs, isLoading: arcsLoading } = useArcs();
  const { data: levels, isLoading: levelsLoading } = useLevels();
  const { data: progress } = useProgress();

  const [filter, setFilter] = useState('all');

  const isLoading = arcsLoading || levelsLoading;

  const unlockedMap = progress?.unlocked_levels_map || {};
  const completedIds = new Set(progress?.completed_level_ids || []);

  const levelsByArc = {};
  if (levels) {
    const levelArr = Array.isArray(levels) ? levels : levels.results || [];
    levelArr.forEach((l) => {
      const arcId = l.arc_id || l.arc?.id || 'misc';
      if (!levelsByArc[arcId]) levelsByArc[arcId] = [];
      levelsByArc[arcId].push(l);
    });
  }

  const arcArr = Array.isArray(arcs) ? arcs : arcs?.results || [];

  const filteredLevels = (levels) => {
    if (filter === 'all') return levels;
    return levels.filter((l) => l.difficulty === filter);
  };

  const handleSelect = (levelId) => {
    navigate(PATHS.levelDetail(levelId));
  };

  if (isLoading) return <SectionLoader />;

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-display font-bold text-zinc-100">SQL Learning Path</h1>
          <p className="text-sm text-zinc-500 mt-1">
            {progress?.levels_completed || 0} of 100 levels completed
          </p>
        </div>

        {/* Filter */}
        <div className="flex items-center gap-2">
          {['all', 'beginner', 'intermediate', 'advanced', 'expert'].map((d) => (
            <button
              key={d}
              onClick={() => setFilter(d)}
              className={`
                px-3 py-1.5 rounded-lg text-xs font-medium capitalize transition-colors
                ${filter === d
                  ? 'bg-brand-emerald text-white'
                  : 'bg-zinc-800 text-zinc-400 hover:bg-zinc-700 hover:text-zinc-200'
                }
              `}
            >
              {d}
            </button>
          ))}
        </div>
      </div>

      {/* Overall progress bar */}
      <div className="p-4 rounded-xl bg-zinc-900/60 border border-zinc-800/60">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs text-zinc-400">Overall Progress</span>
          <span className="text-xs text-zinc-500">
            {progress?.completion_percentage?.toFixed(1) || 0}%
          </span>
        </div>
        <div className="h-2 bg-zinc-800 rounded-full overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-emerald-500 to-teal-500 rounded-full transition-all duration-700"
            style={{ width: `${progress?.completion_percentage || 0}%` }}
          />
        </div>
      </div>

      {/* Legend */}
      <div className="flex items-center gap-6 text-xs text-zinc-500">
        <span className="flex items-center gap-1.5"><span className="w-3 h-3 rounded-full bg-emerald-500" />Completed</span>
        <span className="flex items-center gap-1.5"><span className="w-3 h-3 rounded-full bg-amber-500" />Unlocked</span>
        <span className="flex items-center gap-1.5"><span className="w-3 h-3 rounded-full bg-zinc-700" />Locked</span>
        <span className="flex items-center gap-1.5"><span className="w-3 h-3 rounded-full bg-purple-500" />Boss Level</span>
      </div>

      {/* Arc sections */}
      {arcArr.length > 0 ? (
        arcArr.map((arc) => (
          <ArcSection
            key={arc.id}
            arc={arc}
            levels={filteredLevels(levelsByArc[arc.id] || [])}
            unlockedMap={unlockedMap}
            completedSet={completedIds}
            onSelect={handleSelect}
          />
        ))
      ) : (
        // Fallback: flat level list if arcs not available
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
          {(Array.isArray(levels) ? levels : levels?.results || []).map((level) => {
            const status = completedIds.has(level.id) ? 'completed'
              : (unlockedMap[level.id] || level.is_unlocked) ? 'unlocked'
              : 'locked';
            return (
              <LevelCard
                key={level.id}
                id={level.id}
                title={level.title}
                status={status}
                difficulty={level.difficulty || 'beginner'}
                isBoss={level.is_boss || false}
                onSelect={handleSelect}
              />
            );
          })}
        </div>
      )}

      {(!levels || (Array.isArray(levels) ? levels : levels?.results || []).length === 0) && (
        <div className="text-center py-16 text-zinc-600">
          <p className="text-4xl mb-3">📚</p>
          <p>Levels are loading or unavailable.</p>
        </div>
      )}
    </div>
  );
}
