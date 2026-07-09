import React from 'react';
import { sentimentColor } from '../lib/utils';

interface Props {
  sentiment?: string | null;
  size?: 'sm' | 'md';
}

export const SentimentBadge: React.FC<Props> = ({ sentiment, size = 'sm' }) => {
  const cls = sentimentColor(sentiment);
  const padding = size === 'sm' ? 'px-2 py-0.5 text-[10px]' : 'px-3 py-1 text-xs';
  return (
    <span className={`${padding} font-bold rounded-full inline-block ${cls}`}>
      {sentiment ?? 'Unknown'}
    </span>
  );
};
