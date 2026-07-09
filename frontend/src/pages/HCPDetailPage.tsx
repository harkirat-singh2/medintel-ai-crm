import React from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import { formatDate } from '../lib/utils';
import type { HCP, InteractionListResponse } from '../types';
import { CardSkeleton, Skeleton } from '../components/Skeleton';
import { EmptyState } from '../components/EmptyState';
import { InteractionCard } from '../components/InteractionCard';
import { SentimentBadge } from '../components/SentimentBadge';
import {
  ArrowLeft, Stethoscope, Mail, Phone, Building2,
  MessageSquareText, CalendarDays, TrendingUp,
} from 'lucide-react';

export const HCPDetailPage: React.FC = () => {
  const { hcpId } = useParams<{ hcpId: string }>();
  const navigate = useNavigate();

  const { data: hcp, isLoading: hcpLoading } = useQuery<HCP>({
    queryKey: ['hcp', hcpId],
    queryFn: () => api.get<HCP>(`/hcps/${hcpId}`),
    enabled: !!hcpId,
  });

  const { data: intData, isLoading: intLoading } = useQuery<InteractionListResponse>({
    queryKey: ['hcp-interactions', hcpId],
    queryFn: () => api.get<InteractionListResponse>(`/hcps/${hcpId}/interactions?limit=50`),
    enabled: !!hcpId,
  });

  const interactions = intData?.items ?? [];

  // Compute quick stats from interactions
  const sentimentCounts = interactions.reduce<Record<string, number>>((acc, i) => {
    if (i.sentiment) acc[i.sentiment] = (acc[i.sentiment] ?? 0) + 1;
    return acc;
  }, {});

  const allProducts = interactions.flatMap((i) => i.products.map((p) => p.product));
  const productFreq = allProducts.reduce<Record<string, number>>((acc, p) => {
    acc[p] = (acc[p] ?? 0) + 1;
    return acc;
  }, {});
  const topProducts = Object.entries(productFreq)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5);

  const lastInteraction = interactions[0];

  return (
    <div className="flex-1 overflow-y-auto p-6 space-y-6 bg-slate-50/50 dark:bg-dark-950/20 min-h-screen transition-colors duration-200">
      {/* Back */}
      <button
        onClick={() => navigate(-1)}
        className="flex items-center space-x-2 text-sm text-slate-500 hover:text-slate-800 dark:hover:text-white transition-colors"
      >
        <ArrowLeft className="w-4 h-4" />
        <span>Back</span>
      </button>

      {/* HCP Profile Header */}
      {hcpLoading ? (
        <div className="p-6 rounded-2xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 shadow-sm">
          <Skeleton lines={3} />
        </div>
      ) : hcp ? (
        <div className="p-6 rounded-2xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 shadow-sm">
          <div className="flex items-start space-x-5">
            <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center text-white shrink-0 shadow-lg shadow-blue-500/20">
              <Stethoscope className="w-8 h-8" />
            </div>
            <div className="flex-1 min-w-0">
              <h2 className="text-xl font-bold text-slate-800 dark:text-white">{hcp.name}</h2>
              <p className="text-sm font-semibold text-indigo-600 dark:text-indigo-400 mt-0.5">{hcp.specialty}</p>
              <div className="flex flex-wrap gap-4 mt-3 text-sm text-slate-500">
                <span className="flex items-center space-x-1.5">
                  <Building2 className="w-3.5 h-3.5 text-slate-400" />
                  <span>{hcp.hospital}</span>
                </span>
                {hcp.email && (
                  <span className="flex items-center space-x-1.5">
                    <Mail className="w-3.5 h-3.5 text-slate-400" />
                    <span>{hcp.email}</span>
                  </span>
                )}
                {hcp.phone && (
                  <span className="flex items-center space-x-1.5">
                    <Phone className="w-3.5 h-3.5 text-slate-400" />
                    <span>{hcp.phone}</span>
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-400 mt-2">Registered {formatDate(hcp.created_at)}</p>
            </div>
            <Link
              to="/log"
              className="shrink-0 flex items-center space-x-1.5 text-xs font-bold text-white bg-blue-600 hover:bg-blue-700 px-3.5 py-2 rounded-xl transition-colors shadow-sm"
            >
              <MessageSquareText className="w-3.5 h-3.5" />
              <span>Log Visit</span>
            </Link>
          </div>
        </div>
      ) : null}

      {/* Stats row */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Total Visits', value: intData?.total ?? '—', icon: CalendarDays, color: 'text-blue-600 dark:text-blue-400', bg: 'bg-blue-50 dark:bg-blue-950/30' },
          { label: 'Last Visit', value: lastInteraction ? formatDate(lastInteraction.date) : '—', icon: CalendarDays, color: 'text-indigo-600 dark:text-indigo-400', bg: 'bg-indigo-50 dark:bg-indigo-950/30' },
          { label: 'Positive Meetings', value: sentimentCounts['Positive'] ?? 0, icon: TrendingUp, color: 'text-emerald-600 dark:text-emerald-400', bg: 'bg-emerald-50 dark:bg-emerald-950/30' },
          { label: 'Products Discussed', value: Object.keys(productFreq).length, icon: MessageSquareText, color: 'text-amber-600 dark:text-amber-400', bg: 'bg-amber-50 dark:bg-amber-950/30' },
        ].map(({ label, value, icon: Icon, color, bg }) => (
          <div key={label} className="p-4 rounded-xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 shadow-sm flex items-center space-x-3">
            <div className={`w-9 h-9 rounded-xl ${bg} flex items-center justify-center ${color} shrink-0`}>
              <Icon className="w-4 h-4" />
            </div>
            <div>
              <p className="text-[10px] text-slate-400 font-medium leading-none mb-0.5">{label}</p>
              <p className="text-base font-extrabold text-slate-800 dark:text-white leading-none">{value}</p>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        {/* Interaction History */}
        <div className="xl:col-span-2 space-y-4">
          <h3 className="font-bold text-slate-800 dark:text-white">Interaction History</h3>
          {intLoading ? (
            <div className="space-y-3">
              {[1, 2, 3].map((i) => <CardSkeleton key={i} />)}
            </div>
          ) : interactions.length === 0 ? (
            <EmptyState title="No interactions yet" description="Log a visit with this doctor to see history here." />
          ) : (
            <div className="space-y-3">
              {interactions.map((i) => (
                <InteractionCard key={i.id} interaction={i} showHcp={false} />
              ))}
            </div>
          )}
        </div>

        {/* Sidebar insights */}
        <div className="space-y-5">
          {/* Top Products */}
          {topProducts.length > 0 && (
            <div className="p-4 rounded-2xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 shadow-sm space-y-3">
              <h4 className="font-bold text-slate-800 dark:text-white text-sm">Products Discussed</h4>
              <div className="space-y-2">
                {topProducts.map(([product, count]) => {
                  const max = topProducts[0][1];
                  return (
                    <div key={product} className="space-y-1">
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-medium text-slate-700 dark:text-slate-300 truncate">{product}</span>
                        <span className="text-slate-400 shrink-0 ml-2">{count}x</span>
                      </div>
                      <div className="h-1.5 bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                        <div className="h-full bg-blue-500 rounded-full" style={{ width: `${(count / max) * 100}%` }} />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* Sentiment breakdown */}
          {Object.keys(sentimentCounts).length > 0 && (
            <div className="p-4 rounded-2xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 shadow-sm space-y-3">
              <h4 className="font-bold text-slate-800 dark:text-white text-sm">Sentiment Breakdown</h4>
              <div className="space-y-2">
                {Object.entries(sentimentCounts).map(([s, count]) => (
                  <div key={s} className="flex items-center justify-between">
                    <SentimentBadge sentiment={s} size="md" />
                    <span className="text-sm font-bold text-slate-600 dark:text-slate-300">{count}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default HCPDetailPage;
