import React from 'react';

interface Props {
  lines?: number;
  className?: string;
}

export const Skeleton: React.FC<Props> = ({ lines = 1, className = '' }) => (
  <div className={`space-y-2 ${className}`}>
    {Array.from({ length: lines }).map((_, i) => (
      <div
        key={i}
        className="h-4 bg-slate-200 dark:bg-slate-800 rounded-lg animate-pulse"
        style={{ width: i === lines - 1 && lines > 1 ? '60%' : '100%' }}
      />
    ))}
  </div>
);

export const CardSkeleton: React.FC = () => (
  <div className="p-4 rounded-xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 space-y-3 animate-pulse">
    <div className="flex items-center space-x-3">
      <div className="w-10 h-10 rounded-full bg-slate-200 dark:bg-slate-800" />
      <div className="flex-1 space-y-2">
        <div className="h-3.5 bg-slate-200 dark:bg-slate-800 rounded w-3/4" />
        <div className="h-3 bg-slate-200 dark:bg-slate-800 rounded w-1/2" />
      </div>
    </div>
    <div className="h-3 bg-slate-200 dark:bg-slate-800 rounded w-full" />
    <div className="h-3 bg-slate-200 dark:bg-slate-800 rounded w-5/6" />
  </div>
);
