import React from 'react';

const STATUS_CONFIGS = {
  submitted: { label: 'Submitted', bg: 'bg-amber-500/10 text-amber-500 border-amber-500/20' },
  in_review: { label: 'In Review', bg: 'bg-blue-500/10 text-blue-500 border-blue-500/20' },
  assigned: { label: 'Assigned', bg: 'bg-purple-500/10 text-purple-500 border-purple-500/20' },
  in_progress: { label: 'In Progress', bg: 'bg-cyan-500/10 text-cyan-500 border-cyan-500/20' },
  resolved: { label: 'Resolved', bg: 'bg-emerald-500/10 text-emerald-500 border-emerald-500/20' },
  rejected: { label: 'Rejected', bg: 'bg-rose-500/10 text-rose-500 border-rose-500/20' },
};

export const StatusBadge = ({ status }) => {
  const config = STATUS_CONFIGS[status?.toLowerCase()] || { label: status, bg: 'bg-slate-500/10 text-slate-500 border-slate-500/20' };

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${config.bg}`}>
      <span className="w-1.5 h-1.5 rounded-full mr-1.5 bg-current animate-pulse" />
      {config.label}
    </span>
  );
};
