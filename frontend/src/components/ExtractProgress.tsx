import React from 'react';
import { useSelector } from 'react-redux';
import type { RootState } from '../store';
import { AlertCircle, CheckCircle2, FileText, Gift, HelpCircle, RefreshCw } from 'lucide-react';

type FieldStatus = 'extracted' | 'missing' | 'not_found' | 'unknown';

const statusClasses: Record<FieldStatus, string> = {
  extracted: 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950/30 dark:text-emerald-300',
  missing: 'bg-rose-50 text-rose-700 dark:bg-rose-950/20 dark:text-rose-300',
  not_found: 'bg-amber-50 text-amber-700 dark:bg-amber-950/20 dark:text-amber-300',
  unknown: 'bg-amber-50 text-amber-700 dark:bg-amber-950/20 dark:text-amber-300',
};

const valueClasses: Record<FieldStatus, string> = {
  extracted: 'text-slate-800 dark:text-white font-semibold',
  missing: 'text-rose-600 dark:text-rose-400 italic',
  not_found: 'text-amber-600 dark:text-amber-400 italic',
  unknown: 'text-slate-400 dark:text-slate-500 italic',
};

const statusLabels: Record<FieldStatus, string> = {
  extracted: 'Extracted',
  missing: 'Missing',
  not_found: 'Not Found',
  unknown: 'Unknown',
};

const renderTextValue = (value: string | null | undefined, status: FieldStatus) => (
  <p className={`text-sm truncate ${valueClasses[status]}`}>{value || 'Not Provided'}</p>
);

const formatDisplayDate = (value?: string | null) => {
  if (!value) return 'Not Provided';
  const parsed = new Date(`${value}T00:00:00`);
  if (Number.isNaN(parsed.getTime())) return value;
  return parsed.toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
};

const formatDisplayTime = (value?: string | null) => {
  if (!value) return 'Not Provided';
  const [hours, minutes] = value.split(':');
  const parsed = new Date();
  parsed.setHours(Number(hours), Number(minutes || 0), 0, 0);
  if (Number.isNaN(parsed.getTime())) return value;
  return parsed.toLocaleTimeString(undefined, {
    hour: 'numeric',
    minute: '2-digit',
  });
};

export const ExtractProgress: React.FC = () => {
  const { extracted_data, missing_fields, validation_errors, isTyping } = useSelector(
    (state: RootState) => state.chat
  );

  const getSentimentColor = (sentiment?: string | null) => {
    if (!sentiment) return 'text-slate-400 bg-slate-100 dark:bg-slate-800';
    const s = sentiment.toLowerCase();
    if (s.includes('pos')) return 'text-emerald-600 bg-emerald-50 dark:bg-emerald-950/30';
    if (s.includes('neg')) return 'text-rose-600 bg-rose-50 dark:bg-rose-950/30';
    return 'text-amber-600 bg-amber-50 dark:bg-amber-950/30';
  };

  const doctorStatus: FieldStatus = extracted_data.hcp_name
    ? validation_errors.hcp_not_found
      ? 'not_found'
      : 'extracted'
    : validation_errors.hcp_name
      ? 'missing'
      : 'unknown';

  const dateStatus: FieldStatus = extracted_data.date ? 'extracted' : validation_errors.date ? 'missing' : 'unknown';
  const timeStatus: FieldStatus = extracted_data.time ? 'extracted' : 'unknown';
  const productsStatus: FieldStatus = extracted_data.products_discussed && extracted_data.products_discussed.length > 0 ? 'extracted' : 'unknown';
  const topicsStatus: FieldStatus = extracted_data.topics_discussed && extracted_data.topics_discussed.length > 0 ? 'extracted' : 'unknown';
  const samplesStatus: FieldStatus = extracted_data.samples_distributed && extracted_data.samples_distributed.length > 0 ? 'extracted' : 'unknown';
  const materialsStatus: FieldStatus = extracted_data.materials_shared && extracted_data.materials_shared.length > 0 ? 'extracted' : 'unknown';

  return (
    <div className="w-80 border-l border-slate-200/60 dark:border-slate-800/60 bg-white/50 dark:bg-dark-900/50 backdrop-blur-md flex flex-col h-screen overflow-y-auto p-4 space-y-5 transition-colors duration-200">
      <div className="flex items-center justify-between">
        <h2 className="font-bold text-slate-800 dark:text-white text-base">Live AI Extraction</h2>
        {isTyping && <RefreshCw className="w-4 h-4 text-indigo-500 animate-spin" />}
      </div>

      <div className="space-y-3">
        <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider">HCP Profile</h3>
        <div className="p-3.5 rounded-xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900/80 space-y-2.5 shadow-sm">
          <div>
            <div className="flex items-center justify-between gap-2">
              <span className="text-[11px] text-slate-400">Doctor Name</span>
              <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wider ${statusClasses[doctorStatus]}`}>
                {statusLabels[doctorStatus]}
              </span>
            </div>
            <div className="flex items-start space-x-1.5 mt-1">
              {doctorStatus === 'extracted' ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-500 shrink-0 mt-0.5" />
              ) : doctorStatus === 'missing' ? (
                <AlertCircle className="w-4 h-4 text-rose-500 shrink-0 mt-0.5" />
              ) : (
                <HelpCircle className="w-4 h-4 text-amber-500 shrink-0 mt-0.5" />
              )}
              {renderTextValue(extracted_data.hcp_name, doctorStatus)}
            </div>
            {validation_errors.hcp_name && (
              <span className="text-[10px] text-rose-500 block mt-1">{validation_errors.hcp_name}</span>
            )}
            {validation_errors.hcp_not_found && (
              <span className="text-[10px] text-amber-500 block mt-1">{validation_errors.hcp_not_found}</span>
            )}
          </div>

          <div>
            <div className="flex items-center justify-between gap-2">
              <span className="text-[11px] text-slate-400">Interaction Date</span>
              <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wider ${statusClasses[dateStatus]}`}>
                {statusLabels[dateStatus]}
              </span>
            </div>
            <div className="flex items-start space-x-1.5 mt-1">
              {dateStatus === 'extracted' ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-500 shrink-0 mt-0.5" />
              ) : dateStatus === 'missing' ? (
                <AlertCircle className="w-4 h-4 text-rose-500 shrink-0 mt-0.5" />
              ) : (
                <HelpCircle className="w-4 h-4 text-amber-500 shrink-0 mt-0.5" />
              )}
              {renderTextValue(formatDisplayDate(extracted_data.date), dateStatus)}
            </div>
            {validation_errors.date && (
              <span className="text-[10px] text-rose-500 block mt-1">{validation_errors.date}</span>
            )}
          </div>

          <div>
            <div className="flex items-center justify-between gap-2">
              <span className="text-[11px] text-slate-400">Time</span>
              <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wider ${statusClasses[timeStatus]}`}>
                {statusLabels[timeStatus]}
              </span>
            </div>
            <div className="flex items-start space-x-1.5 mt-1">
              {timeStatus === 'extracted' ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-500 shrink-0 mt-0.5" />
              ) : (
                <HelpCircle className="w-4 h-4 text-amber-500 shrink-0 mt-0.5" />
              )}
              {renderTextValue(formatDisplayTime(extracted_data.time), timeStatus)}
            </div>
          </div>
        </div>
      </div>

      <div className="space-y-3">
        <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Sentiment & Discussions</h3>
        <div className="p-3.5 rounded-xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900/80 space-y-3 shadow-sm">
          <div>
            <span className="text-[11px] text-slate-400 block mb-1">Sentiment</span>
            <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold inline-block ${getSentimentColor(extracted_data.sentiment)}`}>
              {extracted_data.sentiment || 'Unknown'}
            </span>
          </div>

          <div>
            <div className="flex items-center justify-between gap-2 mb-1.5">
              <span className="text-[11px] text-slate-400">Products Discussed</span>
              <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wider ${statusClasses[productsStatus]}`}>
                {statusLabels[productsStatus]}
              </span>
            </div>
            {extracted_data.products_discussed && extracted_data.products_discussed.length > 0 ? (
              <div className="flex flex-wrap gap-1">
                {extracted_data.products_discussed.map((p, idx) => (
                  <span key={idx} className="text-[11px] font-semibold text-blue-600 dark:text-blue-400 bg-blue-50 dark:bg-blue-950/30 px-2 py-0.5 rounded">
                    {p}
                  </span>
                ))}
              </div>
            ) : (
              <span className="text-xs text-slate-400 italic">Not Provided</span>
            )}
          </div>

          <div>
            <div className="flex items-center justify-between gap-2 mb-1.5">
              <span className="text-[11px] text-slate-400">Topics Discussed</span>
              <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wider ${statusClasses[topicsStatus]}`}>
                {statusLabels[topicsStatus]}
              </span>
            </div>
            {extracted_data.topics_discussed && extracted_data.topics_discussed.length > 0 ? (
              <div className="flex flex-wrap gap-1">
                {extracted_data.topics_discussed.map((topic, idx) => (
                  <span key={idx} className="text-[11px] font-semibold text-indigo-600 dark:text-indigo-400 bg-indigo-50 dark:bg-indigo-950/30 px-2 py-0.5 rounded">
                    {topic}
                  </span>
                ))}
              </div>
            ) : (
              <span className="text-xs text-slate-400 italic">Not Provided</span>
            )}
          </div>
        </div>
      </div>

      <div className="space-y-3">
        <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Assets Distributed</h3>
        <div className="p-3.5 rounded-xl border border-slate-200/60 dark:border-slate-800/60 bg-white dark:bg-dark-900/80 space-y-3 shadow-sm">
          <div>
            <div className="flex items-center justify-between gap-2 mb-1">
              <div className="flex items-center space-x-1">
                <Gift className="w-3.5 h-3.5 text-amber-500" />
                <span className="text-[11px] text-slate-400">Samples distributed</span>
              </div>
              <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wider ${statusClasses[samplesStatus]}`}>
                {statusLabels[samplesStatus]}
              </span>
            </div>
            {extracted_data.samples_distributed && extracted_data.samples_distributed.length > 0 ? (
              <ul className="text-xs space-y-1 text-slate-700 dark:text-slate-300 font-medium">
                {extracted_data.samples_distributed.map((sample, idx) => (
                  <li key={idx}>- {sample.product} (x{sample.quantity})</li>
                ))}
              </ul>
            ) : (
              <span className="text-xs text-slate-400 italic">Not Provided</span>
            )}
          </div>

          <div>
            <div className="flex items-center justify-between gap-2 mb-1">
              <div className="flex items-center space-x-1">
                <FileText className="w-3.5 h-3.5 text-blue-500" />
                <span className="text-[11px] text-slate-400">Materials shared</span>
              </div>
              <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wider ${statusClasses[materialsStatus]}`}>
                {statusLabels[materialsStatus]}
              </span>
            </div>
            {extracted_data.materials_shared && extracted_data.materials_shared.length > 0 ? (
              <ul className="text-xs space-y-1 text-slate-700 dark:text-slate-300 font-medium">
                {extracted_data.materials_shared.map((material, idx) => (
                  <li key={idx}>- {material.name}</li>
                ))}
              </ul>
            ) : (
              <span className="text-xs text-slate-400 italic">Not Provided</span>
            )}
          </div>
        </div>
      </div>

      {missing_fields.length > 0 && (
        <div className="p-3 rounded-xl bg-rose-50 dark:bg-rose-950/20 border border-rose-100 dark:border-rose-950/30 text-rose-700 dark:text-rose-400">
          <div className="flex items-center space-x-1.5 mb-1">
            <HelpCircle className="w-4 h-4 shrink-0" />
            <h4 className="text-xs font-semibold uppercase tracking-wider">Required Details</h4>
          </div>
          <ul className="text-xs space-y-0.5 list-disc pl-4 font-medium">
            {missing_fields.map((field, idx) => (
              <li key={idx}>{field}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

export default ExtractProgress;
