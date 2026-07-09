import React, { useEffect, useState, useRef } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useQuery } from '@tanstack/react-query';
import toast from 'react-hot-toast';
import type { RootState } from '../store';
import { addMessage, setAgentState, setTyping, clearChat } from '../features/chatSlice';
import { ExtractProgress } from '../components/ExtractProgress';
import { api } from '../lib/api';
import type { HCPListResponse } from '../types';
import { Send, FileInput, MessageSquare, CheckCircle2, HelpCircle, Loader2 } from 'lucide-react';

const formatDisplayDate = (value?: string | null) => {
  if (!value) return 'Not Provided';
  const parsed = new Date(`${value}T00:00:00`);
  if (Number.isNaN(parsed.getTime())) return value;
  return parsed.toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' });
};

const formatDisplayTime = (value?: string | null) => {
  if (!value) return 'Not Provided';
  const [hours, minutes] = value.split(':');
  const parsed = new Date();
  parsed.setHours(Number(hours), Number(minutes ?? 0), 0, 0);
  if (Number.isNaN(parsed.getTime())) return value;
  return parsed.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' });
};

export const InteractionPage: React.FC = () => {
  const dispatch = useDispatch();
  const { messages, session_id, isTyping, confirmed, ai_insights, saved_interaction, refresh_dashboard } =
    useSelector((s: RootState) => s.chat);

  const [activeMode, setActiveMode] = useState<'ai' | 'manual'>('ai');
  const [userInput, setUserInput] = useState('');
  const chatEndRef = useRef<HTMLDivElement>(null);

  // Manual form state
  const [selectedHcpId, setSelectedHcpId] = useState('');
  const [date, setDate] = useState(new Date().toISOString().split('T')[0]);
  const [time, setTime] = useState('12:00:00');
  const [sentiment, setSentiment] = useState('Positive');
  const [notes, setNotes] = useState('');
  const [outcomes, setOutcomes] = useState('');
  const [productsDiscussed, setProductsDiscussed] = useState('');
  const [topicsDiscussed, setTopicsDiscussed] = useState('');
  const [fuTask, setFuTask] = useState('');
  const [fuDueDate, setFuDueDate] = useState('');
  const [manualLoading, setManualLoading] = useState(false);

  const { data: hcpData } = useQuery<HCPListResponse>({
    queryKey: ['hcps-all'],
    queryFn: () => api.get<HCPListResponse>('/hcps/?limit=100'),
  });
  const hcps = hcpData?.items ?? [];

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  useEffect(() => {
    if (!refresh_dashboard || !saved_interaction) return;
    window.dispatchEvent(new CustomEvent('medintel:interaction-saved', { detail: saved_interaction }));
  }, [refresh_dashboard, saved_interaction]);

  const handleSendChatMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!userInput.trim()) return;
    const message = userInput;
    setUserInput('');
    dispatch(addMessage({ sender: 'user', text: message }));
    dispatch(setTyping(true));
    try {
      const data = await api.post<any>('/chat/message', { message, session_id: session_id ?? undefined });
      dispatch(setAgentState(data));
      if (data.saved_interaction) toast.success('Interaction logged successfully!');
    } catch (err: any) {
      dispatch(addMessage({ sender: 'agent', text: `Error: ${err.message}` }));
      toast.error(err.message ?? 'Failed to reach assistant');
    } finally {
      dispatch(setTyping(false));
    }
  };

  const handleManualSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedHcpId) { toast.error('Please select a Healthcare Professional.'); return; }
    setManualLoading(true);
    try {
      await api.post('/interactions/', {
        hcp_id: selectedHcpId,
        date,
        time: time || undefined,
        sentiment,
        notes: notes || undefined,
        outcomes: outcomes || undefined,
        products_discussed: productsDiscussed ? productsDiscussed.split(',').map((p) => p.trim()).filter(Boolean) : [],
        topics_discussed: topicsDiscussed ? topicsDiscussed.split(',').map((t) => t.trim()).filter(Boolean) : [],
        samples_distributed: [],
        materials_shared: [],
        follow_ups: fuTask ? [{ task: fuTask, due_date: fuDueDate || undefined, completed: false }] : [],
      });
      toast.success('Interaction logged successfully!');
      window.dispatchEvent(new CustomEvent('medintel:interaction-saved'));
      setSelectedHcpId(''); setNotes(''); setOutcomes('');
      setProductsDiscussed(''); setTopicsDiscussed(''); setFuTask(''); setFuDueDate('');
    } catch (err: any) {
      toast.error(err.message ?? 'Failed to submit interaction');
    } finally {
      setManualLoading(false);
    }
  };

  const inputCls = 'p-2.5 text-sm rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-dark-900 dark:text-white outline-none focus:border-blue-500 shadow-sm transition-colors';

  return (
    <div className="flex-1 flex overflow-hidden h-screen bg-slate-50/50 dark:bg-dark-950/20 transition-colors duration-200">
      {/* Left */}
      <div className="flex-1 flex flex-col h-full overflow-hidden p-6 space-y-4">
        {/* Header + tabs */}
        <div className="flex items-center justify-between border-b border-slate-200/60 dark:border-slate-800/60 pb-4 shrink-0">
          <div>
            <h2 className="text-xl font-bold text-slate-800 dark:text-white">Log Interaction</h2>
            <p className="text-xs text-slate-400">AI assistant or manual form — both create identical records.</p>
          </div>
          <div className="flex p-0.5 rounded-xl bg-slate-200/50 dark:bg-slate-800/50 border border-slate-200/10">
            {(['ai', 'manual'] as const).map((mode) => (
              <button
                key={mode}
                onClick={() => setActiveMode(mode)}
                className={`flex items-center space-x-1.5 px-4 py-2 rounded-lg text-xs font-semibold transition-all ${
                  activeMode === mode
                    ? 'bg-white dark:bg-dark-900 text-blue-600 dark:text-blue-400 shadow-sm'
                    : 'text-slate-500 hover:text-slate-700 dark:hover:text-slate-300'
                }`}
              >
                {mode === 'ai' ? <MessageSquare className="w-3.5 h-3.5" /> : <FileInput className="w-3.5 h-3.5" />}
                <span>{mode === 'ai' ? 'AI Assistant' : 'Manual Form'}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-hidden relative">
          {/* AI Mode */}
          {activeMode === 'ai' && (
            <div className="h-full flex flex-col justify-between overflow-hidden">
              <div className="flex-1 overflow-y-auto space-y-4 pr-1 pb-4">
                {messages.map((m) => (
                  <div key={m.id} className={`flex ${m.sender === 'user' ? 'justify-end' : 'justify-start'}`}>
                    <div className={`max-w-[72%] p-4 rounded-2xl text-sm leading-relaxed shadow-sm ${
                      m.sender === 'user'
                        ? 'bg-blue-600 text-white rounded-tr-none'
                        : 'bg-white dark:bg-dark-900 text-slate-800 dark:text-slate-200 border border-slate-200/60 dark:border-slate-800/60 rounded-tl-none'
                    }`}>
                      <p className="whitespace-pre-line">{m.text}</p>
                      <span className="text-[10px] text-slate-400 dark:text-slate-500 block text-right mt-1.5">{m.timestamp}</span>
                    </div>
                  </div>
                ))}

                {isTyping && (
                  <div className="flex justify-start">
                    <div className="bg-white dark:bg-dark-900 border border-slate-200/60 dark:border-slate-800/60 p-4 rounded-2xl rounded-tl-none flex items-center space-x-1 shadow-sm">
                      {[0, 150, 300].map((delay) => (
                        <div key={delay} className="w-1.5 h-1.5 bg-indigo-500 rounded-full animate-bounce" style={{ animationDelay: `${delay}ms` }} />
                      ))}
                    </div>
                  </div>
                )}

                {saved_interaction && (
                  <div className="space-y-4 pt-2">
                    <div className="rounded-2xl border border-emerald-200/70 dark:border-emerald-900/40 bg-emerald-50/80 dark:bg-emerald-950/20 p-5 shadow-sm">
                      <div className="flex items-center space-x-2 mb-4">
                        <CheckCircle2 className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />
                        <h3 className="text-sm font-bold text-emerald-700 dark:text-emerald-300">Interaction Logged Successfully</h3>
                      </div>
                      <div className="grid grid-cols-2 gap-4 text-sm">
                        {[
                          ['Doctor', saved_interaction.hcp_name],
                          ['Date', formatDisplayDate(saved_interaction.date)],
                          ['Time', formatDisplayTime(saved_interaction.time)],
                          ['Sentiment', saved_interaction.sentiment],
                        ].map(([label, value]) => (
                          <div key={label}>
                            <span className="text-[11px] uppercase tracking-wider text-emerald-700/70 dark:text-emerald-300/70">{label}</span>
                            <p className="mt-1 font-semibold text-slate-800 dark:text-white">{value ?? 'Not Provided'}</p>
                          </div>
                        ))}
                        <div>
                          <span className="text-[11px] uppercase tracking-wider text-emerald-700/70 dark:text-emerald-300/70">Products</span>
                          <div className="mt-1 space-y-0.5">
                            {saved_interaction.products?.length
                              ? saved_interaction.products.map((p, i) => <p key={i} className="font-semibold text-slate-800 dark:text-white">- {p}</p>)
                              : <p className="text-slate-400 italic text-xs">Not Provided</p>}
                          </div>
                        </div>
                        <div>
                          <span className="text-[11px] uppercase tracking-wider text-emerald-700/70 dark:text-emerald-300/70">Follow-up</span>
                          <div className="mt-1 space-y-0.5">
                            {saved_interaction.follow_ups?.length
                              ? saved_interaction.follow_ups.map((fu, i) => (
                                  <p key={i} className="font-semibold text-slate-800 dark:text-white">
                                    - {fu.task}{fu.due_date ? ` (${fu.due_date})` : ''}
                                  </p>
                                ))
                              : <p className="text-slate-400 italic text-xs">Not Provided</p>}
                          </div>
                        </div>
                      </div>
                    </div>

                    {ai_insights.length > 0 && (
                      <div className="rounded-2xl border border-slate-200/70 dark:border-slate-800/70 bg-white dark:bg-dark-900 p-5 shadow-sm">
                        <div className="flex items-center space-x-2 mb-3">
                          <HelpCircle className="w-4 h-4 text-indigo-500" />
                          <h3 className="text-sm font-bold text-slate-800 dark:text-white">AI Insights</h3>
                        </div>
                        <ul className="space-y-2 text-sm text-slate-700 dark:text-slate-300">
                          {ai_insights.map((insight, i) => (
                            <li key={i} className="flex items-start space-x-2">
                              <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-indigo-500 shrink-0" />
                              <span>{insight}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                )}
                <div ref={chatEndRef} />
              </div>

              {/* Chat input */}
              <form onSubmit={handleSendChatMessage} className="p-3 border border-slate-200/60 dark:border-slate-800/60 rounded-2xl bg-white dark:bg-dark-900 flex items-center space-x-2 shrink-0 shadow-sm">
                <input
                  type="text"
                  disabled={confirmed}
                  placeholder={confirmed ? 'Interaction logged. Start a new chat to log another.' : 'Describe your doctor visit naturally…'}
                  value={userInput}
                  onChange={(e) => setUserInput(e.target.value)}
                  className="flex-1 bg-transparent border-none outline-none dark:text-white placeholder-slate-400 text-sm px-2 disabled:opacity-50"
                />
                {confirmed ? (
                  <button type="button" onClick={() => dispatch(clearChat())}
                    className="px-3.5 py-2 text-xs font-bold text-white bg-indigo-600 hover:bg-indigo-700 rounded-xl transition-colors">
                    New Chat
                  </button>
                ) : (
                  <button type="submit" disabled={!userInput.trim() || isTyping}
                    className="p-2 bg-blue-600 text-white rounded-xl hover:bg-blue-700 disabled:opacity-50 transition-all shadow-md shadow-blue-500/20">
                    <Send className="w-4 h-4" />
                  </button>
                )}
              </form>
            </div>
          )}

          {/* Manual Form */}
          {activeMode === 'manual' && (
            <form onSubmit={handleManualSubmit} className="h-full overflow-y-auto pr-1 pb-4 space-y-5">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="flex flex-col space-y-1.5">
                  <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Doctor / HCP</label>
                  <select required value={selectedHcpId} onChange={(e) => setSelectedHcpId(e.target.value)} className={inputCls}>
                    <option value="">Select Doctor</option>
                    {hcps.map((hcp) => (
                      <option key={hcp.id} value={hcp.id}>{hcp.name} ({hcp.specialty} · {hcp.hospital})</option>
                    ))}
                  </select>
                </div>

                <div className="flex flex-col space-y-1.5">
                  <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Sentiment</label>
                  <select value={sentiment} onChange={(e) => setSentiment(e.target.value)} className={inputCls}>
                    <option>Positive</option>
                    <option>Neutral</option>
                    <option>Negative</option>
                  </select>
                </div>

                <div className="flex flex-col space-y-1.5">
                  <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Date</label>
                  <input type="date" required value={date} onChange={(e) => setDate(e.target.value)} className={inputCls} />
                </div>

                <div className="flex flex-col space-y-1.5">
                  <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Time</label>
                  <input type="time" value={time} onChange={(e) => setTime(e.target.value)} className={inputCls} />
                </div>

                <div className="flex flex-col space-y-1.5">
                  <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Products Discussed (comma-separated)</label>
                  <input type="text" placeholder="CardioShield, SpineRestore" value={productsDiscussed} onChange={(e) => setProductsDiscussed(e.target.value)} className={inputCls} />
                </div>

                <div className="flex flex-col space-y-1.5">
                  <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Topics Discussed (comma-separated)</label>
                  <input type="text" placeholder="Dosing guidelines, Study results" value={topicsDiscussed} onChange={(e) => setTopicsDiscussed(e.target.value)} className={inputCls} />
                </div>

                <div className="flex flex-col space-y-1.5 md:col-span-2">
                  <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Outcomes / Agreements</label>
                  <textarea rows={2} placeholder="What agreements or decisions were reached?" value={outcomes} onChange={(e) => setOutcomes(e.target.value)} className={`${inputCls} resize-none`} />
                </div>

                <div className="flex flex-col space-y-1.5 md:col-span-2">
                  <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">General Notes</label>
                  <textarea rows={3} placeholder="Any detailed thoughts or observations…" value={notes} onChange={(e) => setNotes(e.target.value)} className={`${inputCls} resize-none`} />
                </div>

                <div className="flex flex-col space-y-1.5">
                  <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Follow-up Task</label>
                  <input type="text" placeholder="Send dosing study PDF" value={fuTask} onChange={(e) => setFuTask(e.target.value)} className={inputCls} />
                </div>

                <div className="flex flex-col space-y-1.5">
                  <label className="text-xs font-semibold text-slate-500 dark:text-slate-400">Task Due Date</label>
                  <input type="date" value={fuDueDate} onChange={(e) => setFuDueDate(e.target.value)} className={inputCls} />
                </div>
              </div>

              <div className="flex justify-end pt-2">
                <button type="submit" disabled={manualLoading}
                  className="bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-semibold px-6 py-2.5 rounded-xl shadow-lg shadow-blue-500/20 active:scale-[0.98] transition-all flex items-center space-x-1.5 text-xs disabled:opacity-60">
                  {manualLoading && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                  <span>Log Interaction</span>
                </button>
              </div>
            </form>
          )}
        </div>
      </div>

      {/* Right extraction panel (AI mode only) */}
      {activeMode === 'ai' && <ExtractProgress />}
    </div>
  );
};

export default InteractionPage;
