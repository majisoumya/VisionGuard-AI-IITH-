import React from 'react';
import { ShieldAlert, ShieldCheck, AlertTriangle } from 'lucide-react';

interface QualityGaugeProps {
  score: number;
  label: string;
  confidence: number;
  size?: number;
}

export const QualityGauge: React.FC<QualityGaugeProps> = ({
  score,
  label,
  confidence,
  size = 180,
}) => {
  const strokeWidth = 14;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const progress = Math.min(100, Math.max(0, score));
  const strokeDashoffset = circumference - (progress / 100) * circumference;

  const normalizedLabel = label.toUpperCase();

  let colorClass = 'text-emerald-500';
  let badgeClass = 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/30';
  let Icon = ShieldCheck;

  if (normalizedLabel === 'DEFECTIVE' || score < 45) {
    colorClass = 'text-rose-500';
    badgeClass = 'bg-rose-500/10 text-rose-600 dark:text-rose-400 border-rose-500/30';
    Icon = ShieldAlert;
  } else if (normalizedLabel === 'DEGRADED' || score < 70) {
    colorClass = 'text-amber-500';
    badgeClass = 'bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/30';
    Icon = AlertTriangle;
  }

  return (
    <div className="flex flex-col items-center justify-center p-4">
      <div className="relative flex items-center justify-center" style={{ width: size, height: size }}>
        {/* SVG Circular Ring */}
        <svg className="w-full h-full transform -rotate-90" viewBox={`0 0 ${size} ${size}`}>
          {/* Background Track */}
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            strokeWidth={strokeWidth}
            className="stroke-slate-200 dark:stroke-slate-800 fill-none"
          />
          {/* Animated Value Arc */}
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            className={`fill-none transition-all duration-1000 ease-out ${colorClass}`}
            stroke="currentColor"
          />
        </svg>

        {/* Center Score & Icon */}
        <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
          <Icon className={`w-6 h-6 mb-1 ${colorClass}`} />
          <span className="text-3xl font-black tracking-tight text-slate-900 dark:text-white">
            {score.toFixed(1)}
          </span>
          <span className="text-xs font-medium text-slate-500 dark:text-slate-400">
            Score / 100
          </span>
        </div>
      </div>

      {/* Quality Label Badge */}
      <div className={`mt-4 px-3.5 py-1.5 rounded-full text-xs font-bold border uppercase tracking-wider flex items-center gap-1.5 ${badgeClass}`}>
        <span className="w-1.5 h-1.5 rounded-full bg-current" />
        <span>{label}</span>
      </div>

      {/* Confidence */}
      <div className="mt-2 text-xs font-medium text-slate-500 dark:text-slate-400">
        AI Confidence: <span className="font-semibold text-slate-700 dark:text-slate-200">{(confidence * 100).toFixed(1)}%</span>
      </div>
    </div>
  );
};
