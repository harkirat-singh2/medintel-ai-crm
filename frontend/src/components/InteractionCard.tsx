import React from 'react';
import { Link } from 'react-router-dom';
import { Calendar, ChevronRight } from 'lucide-react';
import type { Interaction } from '../types';
import { formatDate } from '../lib/utils';
import { SentimentBadge } from './SentimentBadge';

interface Props {
  interaction: Interaction;
  showHcp?: boolean;
}

export const InteractionCard: React.FC<Props> = ({ interaction, showHcp = true }) => (
  <Link
    to={`/interactions/${interaction.id}`}
    className="block p-4 rounded-xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 shadow-sm hover:shadow-md hover:border-blue-200 dark:hover:border-blue-900/50 transition-all group"
  >
    <div className="flex items-start justify-between gap-2">
      <div className="space-y-1 min-w-0">
        {showHcp && interaction.hcp && (
          <p className="text-xs font-bold text-blue-600 dark:text-blue-400 truncate">{interaction.hcp.name}</p>
        )}
        <div className="flex items-center space-x-1.5 text-slate-400">
          <Calendar className="w-3 h-3 shrink-0" />
          <span className="text-xs">{formatDate(interaction.date)}</span>
        </div>
      </div>
      <div className="flex items-center space-x-2 shrink-0">
        <SentimentBadge sentiment={interaction.sentiment} />
        <ChevronRight className="w-3.5 h-3.5 text-slate-300 group-hover:text-blue-400 transition-colors" />
      </div>
    </div>

    {interaction.products.length > 0 && (
      <div className="flex flex-wrap gap-1 mt-2.5">
        {interaction.products.slice(0, 3).map((p, i) => (
          <span key={i} className="text-[10px] bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 px-2 py-0.5 rounded font-medium">
            {p.product}
          </span>
        ))}
        {interaction.products.length > 3 && (
          <span className="text-[10px] text-slate-400">+{interaction.products.length - 3} more</span>
        )}
      </div>
    )}

    {(interaction.notes || interaction.outcomes) && (
      <p className="text-xs text-slate-500 dark:text-slate-400 mt-2 line-clamp-2">
        {interaction.notes ?? interaction.outcomes}
      </p>
    )}

    {interaction.follow_ups.some((f) => !f.completed) && (
      <div className="mt-2.5 pt-2.5 border-t border-slate-100 dark:border-slate-800/80">
        <p className="text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-0.5">Follow-up</p>
        <p className="text-xs text-slate-600 dark:text-slate-300 truncate">
          {interaction.follow_ups.find((f) => !f.completed)?.task}
        </p>
      </div>
    )}
  </Link>
);
