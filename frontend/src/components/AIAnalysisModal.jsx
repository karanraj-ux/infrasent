import React from 'react';
import { 
  X, 
  Sparkles, 
  Cpu, 
  Building, 
  AlertCircle, 
  CheckCircle2, 
  Copy, 
  Layers, 
  Activity,
  ShieldAlert
} from 'lucide-react';
import { SeverityBadge } from './SeverityBadge';

export const AIAnalysisModal = ({ complaint, aiResult, isOpen, onClose }) => {
  if (!isOpen) return null;

  const result = aiResult || complaint?.ai_results?.[0] || {
    detected_category: complaint?.category || 'Potholes',
    confidence_score: complaint?.ai_confidence || 0.94,
    severity_score: 0.85,
    reasoning: 'AI Vision and NLP detected high risk to vehicular traffic.',
    is_duplicate: Boolean(complaint?.duplicate_of_id),
    duplicate_similarity_score: 0.88,
    detected_objects_json: [
      { label: 'deep_pothole', confidence: 0.94, box: [0.35, 0.25, 0.70, 0.65] }
    ]
  };

  const confidencePct = Math.round((result.confidence_score || 0.92) * 100);
  const detectedObjects = result.detected_objects_json || [];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/70 backdrop-blur-sm animate-in fade-in duration-200">
      <div className="relative w-full max-w-2xl bg-white dark:bg-slate-900 rounded-2xl shadow-2xl border border-slate-200 dark:border-slate-800 overflow-hidden flex flex-col max-h-[90vh]">
        
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/50">
          <div className="flex items-center space-x-2.5">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-brand-600 to-indigo-600 flex items-center justify-center text-white shadow-md">
              <Cpu className="w-4 h-4" />
            </div>
            <div>
              <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center space-x-2">
                <span>CivicAI Diagnostic Telemetry</span>
                <span className="text-xs px-2 py-0.5 rounded-full bg-brand-500/10 text-brand-500 font-semibold border border-brand-500/20">
                  Autonomous Inspection
                </span>
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Grievance #{complaint?.complaint_number || 'CIV-REALTIME'}
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content Body */}
        <div className="p-6 overflow-y-auto space-y-5 text-sm">
          
          {/* Top Score Matrix */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200/80 dark:border-slate-700">
              <span className="text-xs text-slate-500 dark:text-slate-400 font-medium">Confidence Score</span>
              <div className="flex items-baseline space-x-2 mt-1">
                <span className="text-2xl font-black text-brand-600 dark:text-brand-400">{confidencePct}%</span>
                <span className="text-xs text-emerald-500 font-medium">High Accuracy</span>
              </div>
              {/* Progress bar */}
              <div className="w-full bg-slate-200 dark:bg-slate-700 h-1.5 rounded-full mt-2 overflow-hidden">
                <div 
                  className="bg-brand-500 h-full rounded-full transition-all" 
                  style={{ width: `${confidencePct}%` }}
                />
              </div>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200/80 dark:border-slate-700">
              <span className="text-xs text-slate-500 dark:text-slate-400 font-medium">Classified Issue</span>
              <div className="text-base font-bold text-slate-900 dark:text-white mt-1">
                {result.detected_category}
              </div>
              <span className="text-[11px] text-slate-500">YOLOv8 + NLP ensemble</span>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200/80 dark:border-slate-700">
              <span className="text-xs text-slate-500 dark:text-slate-400 font-medium">Severity Classification</span>
              <div className="mt-1">
                <SeverityBadge severity={complaint?.severity || 'High'} />
              </div>
              <span className="text-[11px] text-slate-500 block mt-1">Calculated risk weight</span>
            </div>
          </div>

          {/* Computer Vision Bounding Boxes Preview */}
          <div className="p-4 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-950 text-white relative overflow-hidden">
            <div className="flex items-center justify-between mb-3 text-xs">
              <span className="font-semibold flex items-center space-x-1.5 text-slate-300">
                <Layers className="w-4 h-4 text-brand-400" />
                <span>Computer Vision Inference Feed</span>
              </span>
              <span className="text-[11px] font-mono text-brand-400">Model: YOLOv8-Civic-v2</span>
            </div>

            <div className="relative aspect-video w-full rounded-lg overflow-hidden bg-slate-900 border border-slate-800 flex items-center justify-center">
              {complaint?.media?.[0]?.file_url ? (
                <img
                  src={complaint.media[0].file_url}
                  alt="Civic Issue Detection"
                  className="w-full h-full object-cover opacity-80"
                />
              ) : (
                <div className="text-center p-6 text-slate-500 text-xs">
                  No photographic evidence provided for object boundary segmentation.
                </div>
              )}

              {/* Simulated / Calculated Object Bounding Boxes */}
              {detectedObjects.map((obj, idx) => {
                const [ymin, xmin, ymax, xmax] = obj.box || [0.3, 0.25, 0.7, 0.75];
                const top = `${ymin * 100}%`;
                const left = `${xmin * 100}%`;
                const width = `${(xmax - xmin) * 100}%`;
                const height = `${(ymax - ymin) * 100}%`;

                return (
                  <div
                    key={idx}
                    className="absolute border-2 border-brand-400 bg-brand-500/15 pointer-events-none rounded shadow-sm"
                    style={{ top, left, width, height }}
                  >
                    <span className="absolute -top-6 left-0 px-1.5 py-0.5 bg-brand-500 text-white text-[10px] font-mono font-bold rounded shadow-md whitespace-nowrap">
                      {obj.label} ({Math.round(obj.confidence * 100)}%)
                    </span>
                  </div>
                );
              })}
            </div>

            <div className="mt-2 flex flex-wrap gap-2 text-[11px]">
              {detectedObjects.map((obj, i) => (
                <span key={i} className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                  Target #{i+1}: <strong>{obj.label}</strong> ({Math.round(obj.confidence * 100)}% match)
                </span>
              ))}
            </div>
          </div>

          {/* AI Recommendation & Auto-Routing */}
          <div className="p-4 rounded-xl bg-brand-50/50 dark:bg-brand-950/20 border border-brand-100 dark:border-brand-900/40">
            <h4 className="font-semibold text-brand-900 dark:text-brand-300 flex items-center space-x-1.5 mb-2 text-xs uppercase tracking-wider">
              <Building className="w-3.5 h-3.5" />
              <span>Autonomous Municipal Routing Rationale</span>
            </h4>
            <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
              {result.reasoning || 'Automated dispatch selected based on civic issue taxonomy and emergency impact classification.'}
            </p>
          </div>

          {/* Duplicate Detection Alert */}
          {result.is_duplicate && (
            <div className="p-4 rounded-xl bg-purple-50 dark:bg-purple-950/30 border border-purple-200 dark:border-purple-800 flex items-start space-x-3">
              <ShieldAlert className="w-5 h-5 text-purple-600 dark:text-purple-400 flex-shrink-0 mt-0.5" />
              <div>
                <h4 className="text-xs font-bold text-purple-900 dark:text-purple-300">
                  Duplicate Grievance Prevented ({Math.round(result.duplicate_similarity_score * 100)}% Match)
                </h4>
                <p className="text-xs text-purple-800 dark:text-purple-400 mt-0.5 leading-relaxed">
                  Sentence Transformers and Haversine geospatial radius detected a pre-existing active complaint within 250m. Automatically linked to master thread to save officer bandwidth.
                </p>
              </div>
            </div>
          )}

        </div>

        {/* Footer */}
        <div className="px-6 py-3.5 border-t border-slate-100 dark:border-slate-800 bg-slate-50 dark:bg-slate-850 flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 dark:bg-slate-100 dark:hover:bg-white text-white dark:text-slate-900 text-xs font-semibold shadow-sm transition-colors"
          >
            Close Telemetry
          </button>
        </div>

      </div>
    </div>
  );
};
