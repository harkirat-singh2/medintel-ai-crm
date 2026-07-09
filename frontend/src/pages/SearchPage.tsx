import React, { useState, useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import type { InteractionListResponse } from '../types';
import { InteractionCard } from '../components/InteractionCard';
import { CardSkeleton } from '../components/Skeleton';
import { EmptyState } from '../components/EmptyState';
import { Search, X } from 'lucide-react';

const SUGGESTIONS = [
  'Show meetings with positive sentiment',
  'CardioPlus discussions',
  'Negative feedback',
  'Meetings this month',
];

export const SearchPage: React.FC = () => {
  const [input, setInput] = useState('');
  const [query, setQuery] = useState('');

  // Debounce
  useEffect(() => {
    if (!input.trim()) { setQuery(''); return; }
    const t = setTimeout(() => setQuery(input.trim()), 400);
    return () => clearTimeout(t);
  }, [input]);

  const { data, isLoading, isFetching } = useQuery<InteractionListResponse>({
    queryKey: ['search', query],
    queryFn: () => api.get<InteractionListResponse>(`/interactions/search?q=${encodeURIComponent(query)}&limit=30`),
    enabled: query.length > 0,
  });

  const interactions = data?.items ?? [];
  const showResults = query.length > 0;

  return (
    <div className="flex-1 overflow-y-auto p-6 space-y-6 bg-slate-50/50 dark:bg-dark-950/20 min-h-screen transition-colors duration-200">
      <div>
        <h2 className="text-2xl font-bold text-slate-800 dark:text-white">Search</h2>
        <p className="text-sm text-slate-500 mt-0.5">Search across all your interactions by product, sentiment, notes, or outcomes.</p>
      </div>

      {/* Search input */}
      <div className="relative max-w-2xl">
        <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
        <input
          type="text"
          autoFocus
          placeholder="e.g. CardioPlus, negative, follow-up..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          className="w-full pl-11 pr-10 py-3 rounded-2xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-dark-900 dark:text-white placeholder-slate-400 focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 outline-none text-sm shadow-sm transition-all"
        />
        {input && (
          <button
            onClick={() => { setInput(''); setQuery(''); }}
            className="absolute right-3.5 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
          >
            <X className="w-4 h-4" />
          </button>
        )}
      </div>

      {/* Suggestions */}
      {!showResults && (
        <div className="space-y-3">
          <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Try searching for</p>
          <div className="flex flex-wrap gap-2">
            {SUGGESTIONS.map((s) => (
              <button
                key={s}
                onClick={() => setInput(s)}
                className="text-xs font-medium text-slate-600 dark:text-slate-300 bg-white dark:bg-dark-900 border border-slate-200/80 dark:border-slate-800 px-3 py-1.5 rounded-xl hover:border-blue-400 hover:text-blue-600 dark:hover:text-blue-400 transition-all shadow-sm"
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Results */}
      {showResults && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <p className="text-sm text-slate-500">
              {isLoading || isFetching ? (
                <span className="inline-flex items-center space-x-1.5">
                  <span className="w-3 h-3 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
                  <span>Searching…</span>
                </span>
              ) : (
                <span><span className="font-bold text-slate-800 dark:text-white">{data?.total ?? 0}</span> results for "{query}"</span>
              )}
            </p>
          </div>

          {isLoading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {[1, 2, 3, 4, 5, 6].map((i) => <CardSkeleton key={i} />)}
            </div>
          ) : interactions.length === 0 ? (
            <EmptyState
              title={`No results for "${query}"`}
              description="Try a different keyword — product name, sentiment, or notes content."
            />
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {interactions.map((i) => <InteractionCard key={i.id} interaction={i} />)}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default SearchPage;
