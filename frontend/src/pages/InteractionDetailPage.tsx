import React from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import { formatDate, formatTime } from '../lib/utils';
import type { Interaction } from '../types';
import { Skeleton } from '../components/Skeleton';
import { SentimentBadge } from '../components/SentimentBadge';
import {
  ArrowLeft, Calendar, Clock, Stethoscope, Package,
  FileText, Gift, CheckCircle2, Circle, Tag, MessageSquare,
} from 'lucide-react';

const Section: React.FC<{ title: string; icon: React.ReactNode; children: React.ReactNode }> = ({ title, icon, children }) => (
  <div className="p-5 rounded-2xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 shadow-sm space-y-3">
    <div className="flex items-center space-x-2">
      <span className="text-slate-400">{icon}</span>
      <h4 className="font-bold text-slate-800 dark:text-white text-sm">{title}</h4>
    </div>
    {children}
  </div>
);

const Field: React.FC<{ label: string; value?: string | null }> = ({ label, value }) => (
  <div>
    <p className="text-[10px] uppercase tracking-wider text-slate-400 font-semibold mb-0.5">{label}</p>
    <p className="text-sm font-semibold text-slate-800 dark:text-white">{value ?? <span className="text-slate-400 italic font-normal">Not Provided</span>}</p>
  </div>
);

export const InteractionDetailPage: React.FC = () => {
  const { interactionId } = useParams<{ interactionId: string }>();
  const navigate = useNavigate();

  const { data: interaction, isLoading } = useQuery<Interaction>({
    queryKey: ['interaction', interactionId],
    queryFn: () => api.get<Interaction>(`/interactions/${interactionId}`),
    enabled: !!interactionId,
  });

  return (
    <div className="flex-1 overflow-y-auto p-6 space-y-6 bg-slate-50/50 dark:bg-dark-950/20 min-h-screen transition-colors duration-200">
      <button
        onClick={() => navigate(-1)}
        className="flex items-center space-x-2 text-sm text-slate-500 hover:text-slate-800 dark:hover:text-white transition-colors"
      >
        <ArrowLeft className="w-4 h-4" />
        <span>Back</span>
      </button>

      {isLoading ? (
        <div className="space-y-4">
          <Skeleton lines={2} />
          <Skeleton lines={4} />
        </div>
      ) : interaction ? (
        <>
          {/* Header */}
          <div className="p-6 rounded-2xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 shadow-sm">
            <div className="flex items-start justify-between gap-4 flex-wrap">
              <div className="space-y-2">
                <div className="flex items-center space-x-2 text-slate-400 text-sm">
                  <Calendar className="w-4 h-4" />
                  <span className="font-semibold text-slate-700 dark:text-slate-200">{formatDate(interaction.date)}</span>
                  {interaction.time && (
                    <>
                      <Clock className="w-4 h-4 ml-2" />
                      <span>{formatTime(interaction.time)}</span>
                    </>
                  )}
                </div>
                {interaction.hcp && (
                  <Link
                    to={`/hcps/${interaction.hcp_id}`}
                    className="flex items-center space-x-2 group"
                  >
                    <div className="w-9 h-9 rounded-xl bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 flex items-center justify-center">
                      <Stethoscope className="w-4 h-4" />
                    </div>
                    <div>
                      <p className="text-base font-bold text-slate-800 dark:text-white group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors">
                        {interaction.hcp.name}
                      </p>
                      <p className="text-xs text-indigo-500 font-semibold">{interaction.hcp.specialty} · {interaction.hcp.hospital}</p>
                    </div>
                  </Link>
                )}
              </div>
              <SentimentBadge sentiment={interaction.sentiment} size="md" />
            </div>
          </div>

          {/* Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {/* Products */}
            <Section title="Products Discussed" icon={<Package className="w-4 h-4" />}>
              {interaction.products.length > 0 ? (
                <div className="flex flex-wrap gap-1.5">
                  {interaction.products.map((p, i) => (
                    <span key={i} className="text-xs font-semibold text-blue-700 dark:text-blue-300 bg-blue-50 dark:bg-blue-950/30 px-2.5 py-1 rounded-lg">
                      {p.product}
                    </span>
                  ))}
                </div>
              ) : <p className="text-sm text-slate-400 italic">Not Provided</p>}
            </Section>

            {/* Topics */}
            <Section title="Topics Discussed" icon={<Tag className="w-4 h-4" />}>
              {interaction.topics.length > 0 ? (
                <div className="flex flex-wrap gap-1.5">
                  {interaction.topics.map((t, i) => (
                    <span key={i} className="text-xs font-semibold text-indigo-700 dark:text-indigo-300 bg-indigo-50 dark:bg-indigo-950/30 px-2.5 py-1 rounded-lg">
                      {t.topic}
                    </span>
                  ))}
                </div>
              ) : <p className="text-sm text-slate-400 italic">Not Provided</p>}
            </Section>

            {/* Outcomes */}
            <Section title="Outcomes & Agreements" icon={<MessageSquare className="w-4 h-4" />}>
              <Field label="Outcomes" value={interaction.outcomes} />
              <Field label="Notes" value={interaction.notes} />
            </Section>

            {/* Samples & Materials */}
            <Section title="Assets Distributed" icon={<Gift className="w-4 h-4" />}>
              <div className="space-y-3">
                <div>
                  <p className="text-[10px] uppercase tracking-wider text-slate-400 font-semibold mb-1.5">Samples</p>
                  {interaction.samples_distributed && interaction.samples_distributed.length > 0 ? (
                    <ul className="space-y-1">
                      {interaction.samples_distributed.map((s, i) => (
                        <li key={i} className="text-sm text-slate-700 dark:text-slate-300 font-medium">
                          {s.product} <span className="text-slate-400">×{s.quantity}</span>
                        </li>
                      ))}
                    </ul>
                  ) : <p className="text-sm text-slate-400 italic">Not Provided</p>}
                </div>
                <div>
                  <p className="text-[10px] uppercase tracking-wider text-slate-400 font-semibold mb-1.5">Materials</p>
                  {interaction.materials_shared && interaction.materials_shared.length > 0 ? (
                    <ul className="space-y-1">
                      {interaction.materials_shared.map((m, i) => (
                        <li key={i} className="flex items-center space-x-1.5 text-sm text-slate-700 dark:text-slate-300 font-medium">
                          <FileText className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                          <span>{m.name}</span>
                        </li>
                      ))}
                    </ul>
                  ) : <p className="text-sm text-slate-400 italic">Not Provided</p>}
                </div>
              </div>
            </Section>
          </div>

          {/* Follow-ups */}
          {interaction.follow_ups.length > 0 && (
            <div className="p-5 rounded-2xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900 shadow-sm space-y-3">
              <h4 className="font-bold text-slate-800 dark:text-white text-sm">Follow-up Tasks</h4>
              <div className="space-y-2">
                {interaction.follow_ups.map((fu) => (
                  <div key={fu.id} className="flex items-start space-x-3 p-3 rounded-xl bg-slate-50 dark:bg-slate-800/50">
                    {fu.completed ? (
                      <CheckCircle2 className="w-4 h-4 text-emerald-500 shrink-0 mt-0.5" />
                    ) : (
                      <Circle className="w-4 h-4 text-amber-500 shrink-0 mt-0.5" />
                    )}
                    <div className="flex-1 min-w-0">
                      <p className={`text-sm font-semibold ${fu.completed ? 'line-through text-slate-400' : 'text-slate-800 dark:text-white'}`}>
                        {fu.task}
                      </p>
                      {fu.due_date && (
                        <p className="text-xs text-slate-400 mt-0.5">Due: {formatDate(fu.due_date)}</p>
                      )}
                    </div>
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${fu.completed ? 'bg-emerald-50 text-emerald-600 dark:bg-emerald-950/30' : 'bg-amber-50 text-amber-600 dark:bg-amber-950/30'}`}>
                      {fu.completed ? 'Done' : 'Pending'}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Metadata */}
          <div className="text-xs text-slate-400 space-y-0.5 pb-4">
            <p>Interaction ID: <span className="font-mono">{interaction.id}</span></p>
            <p>Logged: {formatDate(interaction.created_at)}</p>
          </div>
        </>
      ) : (
        <p className="text-slate-400 text-sm">Interaction not found.</p>
      )}
    </div>
  );
};

export default InteractionDetailPage;
