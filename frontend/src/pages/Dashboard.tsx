import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import toast from 'react-hot-toast';
import { api } from '../lib/api';
import { formatDate, monthLabel, sentimentDot } from '../lib/utils';
import type { HCPListResponse, InteractionListResponse, DashboardStats } from '../types';
import { CardSkeleton } from '../components/Skeleton';
import { EmptyState } from '../components/EmptyState';
import { InteractionCard } from '../components/InteractionCard';
import {
  Users, MessageSquareText, CalendarCheck, TrendingUp,
  PlusCircle, Loader2, Stethoscope, Clock, ChevronRight,
  BarChart2, AlertCircle,
} from 'lucide-react';

// ── Add Doctor Modal ──────────────────────────────────────────────────────────
const AddDoctorModal: React.FC<{ onClose: () => void; onSaved: () => void }> = ({ onClose, onSaved }) => {
  const [form, setForm] = useState({ name: '', specialty: '', hospital: '', email: '', phone: '' });
  const [loading, setLoading] = useState(false);

  const set = (k: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement>) =>
    setForm((p) => ({ ...p, [k]: e.target.value }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.post('/hcps/', {
        name: form.name,
        specialty: form.specialty,
        hospital: form.hospital,
        email: form.email || undefined,
        phone: form.phone || undefined,
      });
      toast.success(`${form.name} registered successfully`);
      onSaved();
      onClose();
    } catch (err: any) {
      toast.error(err.message ?? 'Failed to add doctor');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm p-4">
      <div className="w-full max-w-md bg-white dark:bg-dark-900 rounded-2xl shadow-2xl border border-slate-200/60 dark:border-slate-800/60 p-6 space-y-5">
        <div className="flex items-center justify-between">
          <h3 className="font-bold text-slate-800 dark:text-white">Register New HCP</h3>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 text-lg leading-none">✕</button>
        </div>
        <form onSubmit={handleSubmit} className="space-y-3">
          {(['name', 'specialty', 'hospital'] as const).map((field) => (
            <input
              key={field}
              required
              type="text"
              placeholder={field.charAt(0).toUpperCase() + field.slice(1)}
              value={form[field]}
              onChange={set(field)}
              className="w-full p-2.5 text-sm rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-dark-950 dark:text-white outline-none focus:border-blue-500 transition-colors"
            />
          ))}
          <div className="grid grid-cols-2 gap-3">
            <input type="email" placeholder="Email (optional)" value={form.email} onChange={set('email')}
              className="p-2.5 text-sm rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-dark-950 dark:text-white outline-none focus:border-blue-500 transition-colors" />
            <input type="text" placeholder="Phone (optional)" value={form.phone} onChange={set('phone')}
              className="p-2.5 text-sm rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-dark-950 dark:text-white outline-none focus:border-blue-500 transition-colors" />
          </div>
          <div className="flex justify-end space-x-3 pt-2">
            <button type="button" onClick={onClose} className="px-4 py-2 text-xs font-semibold text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-xl transition-colors">
              Cancel
            </button>
            <button type="submit" disabled={loading}
              className="px-4 py-2 text-xs font-bold text-white bg-blue-600 hover:bg-blue-700 rounded-xl flex items-center space-x-1.5 transition-colors disabled:opacity-60">
              {loading && <Loader2 className="w-3 h-3 animate-spin" />}
              <span>Save Profile</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

// ── Mini bar chart ────────────────────────────────────────────────────────────
const MiniBarChart: React.FC<{ data: Array<{ month: string; count: number }> }> = ({ data }) => {
  const sorted = [...data].reverse();
  const max = Math.max(...sorted.map((d) => d.count), 1);
  return (
    <div className="flex items-end space-x-1.5 h-16">
      {sorted.map((d) => (
        <div key={d.month} className="flex-1 flex flex-col items-center space-y-1 group">
          <div
            className="w-full bg-blue-500/80 dark:bg-blue-500/60 rounded-t-sm transition-all group-hover:bg-blue-600"
            style={{ height: `${Math.max((d.count / max) * 52, 4)}px` }}
            title={`${d.count} interactions`}
          />
          <span className="text-[9px] text-slate-400 leading-none">{monthLabel(d.month)}</span>
        </div>
      ))}
    </div>
  );
};

// ── Dashboard ─────────────────────────────────────────────────────────────────
export const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const [showAddDoctor, setShowAddDoctor] = useState(false);
  const [hcpSearch, setHcpSearch] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');

  useEffect(() => {
    const t = setTimeout(() => setDebouncedSearch(hcpSearch), 300);
    return () => clearTimeout(t);
  }, [hcpSearch]);

  const { data: stats, isLoading: statsLoading, refetch: refetchStats } = useQuery<DashboardStats>({
    queryKey: ['stats'],
    queryFn: () => api.get<DashboardStats>('/interactions/stats'),
    retry: false,
  });

  const { data: hcpData, isLoading: hcpsLoading, refetch: refetchHcps } = useQuery<HCPListResponse>({
    queryKey: ['hcps', debouncedSearch],
    queryFn: () => api.get<HCPListResponse>(`/hcps/?search=${encodeURIComponent(debouncedSearch)}&limit=20`),
    retry: false,
  });

  const { data: interactionsData, isLoading: intLoading, refetch: refetchInteractions } = useQuery<InteractionListResponse>({
    queryKey: ['interactions-recent'],
    queryFn: () => api.get<InteractionListResponse>('/interactions/?limit=10'),
    retry: false,
  });

  // Listen for interaction-saved events from the chat page
  useEffect(() => {
    const refresh = () => {
      void refetchStats();
      void refetchInteractions();
    };
    window.addEventListener('medintel:interaction-saved', refresh);
    return () => window.removeEventListener('medintel:interaction-saved', refresh);
  }, [refetchStats, refetchInteractions]);

  const hcps = hcpData?.items ?? [];
  const interactions = interactionsData?.items ?? [];

  const kpis = [
    {
      label: 'Registered Doctors',
      value: hcpData?.total ?? '—',
      icon: Users,
      color: 'text-blue-600 dark:text-blue-400',
      bg: 'bg-blue-50 dark:bg-blue-950/30',
    },
    {
      label: 'Total Interactions',
      value: stats?.total_interactions ?? '—',
      icon: MessageSquareText,
      color: 'text-indigo-600 dark:text-indigo-400',
      bg: 'bg-indigo-50 dark:bg-indigo-950/30',
    },
    {
      label: "Today's Meetings",
      value: stats?.today_count ?? '—',
      icon: CalendarCheck,
      color: 'text-emerald-600 dark:text-emerald-400',
      bg: 'bg-emerald-50 dark:bg-emerald-950/30',
    },
    {
      label: 'Pending Follow-ups',
      value: stats?.pending_follow_ups?.length ?? '—',
      icon: Clock,
      color: 'text-amber-600 dark:text-amber-400',
      bg: 'bg-amber-50 dark:bg-amber-950/30',
    },
  ];

  return (
    <div className="flex-1 overflow-y-auto p-6 space-y-6 bg-slate-50/50 dark:bg-dark-950/20 min-h-screen transition-colors duration-200">
      {showAddDoctor && (
        <AddDoctorModal
          onClose={() => setShowAddDoctor(false)}
          onSaved={() => { void refetchHcps(); void refetchStats(); }}
        />
      )}

      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-800 dark:text-white">Dashboard</h2>
          <p className="text-sm text-slate-500 mt-0.5">Your pharmaceutical sales workspace</p>
        </div>
        <button
          onClick={() => navigate('/log')}
          className="flex items-center space-x-2 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white text-xs font-bold px-4 py-2.5 rounded-xl shadow-lg shadow-blue-500/20 transition-all"
        >
          <PlusCircle className="w-4 h-4" />
          <span>Log Interaction</span>
        </button>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 xl:grid-cols-4 gap-4">
        {kpis.map(({ label, value, icon: Icon, color, bg }) => (
          <div key={label} className="p-5 rounded-2xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 shadow-sm flex items-center space-x-4">
            <div className={`w-11 h-11 rounded-xl ${bg} flex items-center justify-center ${color} shrink-0`}>
              <Icon className="w-5 h-5" />
            </div>
            <div>
              <p className="text-xs text-slate-400 font-medium leading-none mb-1">{label}</p>
              <h3 className="text-2xl font-extrabold text-slate-800 dark:text-white leading-none">
                {statsLoading || hcpsLoading ? (
                  <span className="inline-block w-8 h-6 bg-slate-200 dark:bg-slate-800 rounded animate-pulse" />
                ) : value}
              </h3>
            </div>
          </div>
        ))}
      </div>

      {/* Main grid */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">

        {/* HCP Directory */}
        <div className="xl:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-bold text-slate-800 dark:text-white">Doctors Directory</h3>
            <button
              onClick={() => setShowAddDoctor(true)}
              className="flex items-center space-x-1.5 text-xs font-bold text-white bg-blue-600 hover:bg-blue-700 px-3 py-1.5 rounded-xl transition-colors"
            >
              <PlusCircle className="w-3.5 h-3.5" />
              <span>Add Doctor</span>
            </button>
          </div>

          <input
            type="text"
            placeholder="Search doctors by name, specialty, or hospital..."
            value={hcpSearch}
            onChange={(e) => setHcpSearch(e.target.value)}
            className="w-full px-4 py-2.5 rounded-xl border border-slate-200/80 dark:border-slate-800 bg-white dark:bg-dark-900 dark:text-white placeholder-slate-400 focus:border-blue-500 outline-none text-sm shadow-sm transition-colors"
          />

          {hcpsLoading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {[1, 2, 3, 4].map((i) => <CardSkeleton key={i} />)}
            </div>
          ) : hcps.length === 0 ? (
            <EmptyState title="No doctors found" description="Register your first HCP to get started." />
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {hcps.map((hcp) => (
                <Link
                  key={hcp.id}
                  to={`/hcps/${hcp.id}`}
                  className="p-4 rounded-xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 shadow-sm flex items-start space-x-3.5 hover:shadow-md hover:border-blue-200 dark:hover:border-blue-900/50 transition-all group"
                >
                  <div className="w-10 h-10 rounded-full bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 flex items-center justify-center shrink-0">
                    <Stethoscope className="w-5 h-5" />
                  </div>
                  <div className="space-y-0.5 truncate w-full">
                    <div className="flex items-center justify-between">
                      <h4 className="font-bold text-slate-800 dark:text-white text-sm leading-tight truncate">{hcp.name}</h4>
                      <ChevronRight className="w-3.5 h-3.5 text-slate-300 group-hover:text-blue-400 transition-colors shrink-0" />
                    </div>
                    <p className="text-xs text-indigo-600 dark:text-indigo-400 font-semibold">{hcp.specialty}</p>
                    <p className="text-[11px] text-slate-400 truncate">{hcp.hospital}</p>
                    <p className="text-[10px] text-slate-400 mt-1">
                      {hcp.email ?? <span className="italic">No email</span>}
                    </p>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </div>

        {/* Right column */}
        <div className="space-y-5">

          {/* Monthly Activity */}
          <div className="p-4 rounded-2xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 shadow-sm space-y-3">
            <div className="flex items-center space-x-2">
              <BarChart2 className="w-4 h-4 text-blue-500" />
              <h4 className="font-bold text-slate-800 dark:text-white text-sm">Monthly Activity</h4>
            </div>
            {statsLoading ? (
              <div className="h-16 bg-slate-100 dark:bg-slate-800 rounded-lg animate-pulse" />
            ) : stats?.monthly_activity && stats.monthly_activity.length > 0 ? (
              <MiniBarChart data={stats.monthly_activity} />
            ) : (
              <p className="text-xs text-slate-400 italic">No activity data yet</p>
            )}
          </div>

          {/* Top Products */}
          <div className="p-4 rounded-2xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 shadow-sm space-y-3">
            <div className="flex items-center space-x-2">
              <TrendingUp className="w-4 h-4 text-indigo-500" />
              <h4 className="font-bold text-slate-800 dark:text-white text-sm">Top Products</h4>
            </div>
            {statsLoading ? (
              <div className="space-y-2">
                {[1, 2, 3].map((i) => <div key={i} className="h-3 bg-slate-200 dark:bg-slate-800 rounded animate-pulse" />)}
              </div>
            ) : stats?.top_products && stats.top_products.length > 0 ? (
              <div className="space-y-2">
                {stats.top_products.map(({ product, count }, i) => {
                  const max = stats.top_products[0].count;
                  return (
                    <div key={i} className="space-y-1">
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-medium text-slate-700 dark:text-slate-300 truncate">{product}</span>
                        <span className="text-slate-400 shrink-0 ml-2">{count}x</span>
                      </div>
                      <div className="h-1.5 bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-indigo-500 rounded-full transition-all"
                          style={{ width: `${(count / max) * 100}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : (
              <p className="text-xs text-slate-400 italic">No product data yet</p>
            )}
          </div>

          {/* Sentiment Breakdown */}
          {stats?.sentiment_breakdown && Object.keys(stats.sentiment_breakdown).length > 0 && (
            <div className="p-4 rounded-2xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 shadow-sm space-y-3">
              <h4 className="font-bold text-slate-800 dark:text-white text-sm">Sentiment Overview</h4>
              <div className="space-y-2">
                {Object.entries(stats.sentiment_breakdown).map(([s, count]) => (
                  <div key={s} className="flex items-center justify-between text-xs">
                    <div className="flex items-center space-x-2">
                      <span className={`w-2 h-2 rounded-full ${sentimentDot(s)}`} />
                      <span className="text-slate-600 dark:text-slate-300 font-medium">{s}</span>
                    </div>
                    <span className="text-slate-400 font-semibold">{count}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Pending Follow-ups */}
          {stats?.pending_follow_ups && stats.pending_follow_ups.length > 0 && (
            <div className="p-4 rounded-2xl border border-amber-200/60 dark:border-amber-900/30 bg-amber-50/50 dark:bg-amber-950/10 shadow-sm space-y-3">
              <div className="flex items-center space-x-2">
                <AlertCircle className="w-4 h-4 text-amber-500" />
                <h4 className="font-bold text-slate-800 dark:text-white text-sm">Pending Follow-ups</h4>
              </div>
              <div className="space-y-2">
                {stats.pending_follow_ups.slice(0, 5).map((fu) => (
                  <Link
                    key={fu.id}
                    to={`/interactions/${fu.interaction_id}`}
                    className="block p-2.5 rounded-lg bg-white dark:bg-dark-900 border border-amber-100 dark:border-amber-900/20 hover:border-amber-300 dark:hover:border-amber-700/40 transition-colors"
                  >
                    <p className="text-xs font-semibold text-slate-700 dark:text-slate-200 line-clamp-1">{fu.task}</p>
                    {fu.due_date && (
                      <p className="text-[10px] text-amber-600 dark:text-amber-400 mt-0.5">Due: {formatDate(fu.due_date)}</p>
                    )}
                  </Link>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Recent Interactions */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="font-bold text-slate-800 dark:text-white">Recent Interactions</h3>
          <Link to="/search" className="text-xs font-semibold text-blue-600 dark:text-blue-400 hover:underline">
            View all →
          </Link>
        </div>
        {intLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            {[1, 2, 3].map((i) => <CardSkeleton key={i} />)}
          </div>
        ) : interactions.length === 0 ? (
          <EmptyState
            title="No interactions logged yet"
            description="Use the Log Interaction page to record your first doctor visit."
          />
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            {interactions.map((i) => <InteractionCard key={i.id} interaction={i} />)}
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
