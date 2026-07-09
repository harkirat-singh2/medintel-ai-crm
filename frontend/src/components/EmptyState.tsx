import React from 'react';
import { Inbox } from 'lucide-react';

interface Props {
  title: string;
  description?: string;
}

export const EmptyState: React.FC<Props> = ({ title, description }) => (
  <div className="flex flex-col items-center justify-center py-16 text-center space-y-3">
    <div className="w-14 h-14 rounded-2xl bg-slate-100 dark:bg-slate-800 flex items-center justify-center">
      <Inbox className="w-7 h-7 text-slate-400" />
    </div>
    <p className="font-semibold text-slate-600 dark:text-slate-300 text-sm">{title}</p>
    {description && <p className="text-xs text-slate-400 max-w-xs">{description}</p>}
  </div>
);
