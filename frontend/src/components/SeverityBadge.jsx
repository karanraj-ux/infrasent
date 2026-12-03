import React from 'react';

const SEVERITY_CONFIGS = {
  Critical: { label: 'Critical', bg: 'bg-rose-500/15 text-rose-500 border-rose-500/30' },
  High: { label: 'High', bg: 'bg-orange-500/15 text-orange-500 border-orange-500/30' },
  Medium: { label: 'Medium', bg: 'bg-yellow-500/15 text-yellow-500 border-yellow-500/30' },
  Low: { label: 'Low', bg: 'bg-emerald-500/15 text-emerald-500 border-emerald-500/30' },
};

export const SeverityBadge = ({ severity }) => {
  const config = SEVERITY_CONFIGS[severity] || SEVERITY_CONFIGS.Medium;

  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-semibold tracking-wide border uppercase ${config.bg}`}>
      {config.label}
    </span>
  );
};
