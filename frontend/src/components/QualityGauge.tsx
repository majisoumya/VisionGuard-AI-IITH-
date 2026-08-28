import React, { useEffect, useState } from 'react';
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
  const [displayScore, setDisplayScore] = useState(0);

  // Smooth numeric counter animation
  useEffect(() => {
    const duration = 1200; // ms
    const startTime = performance.now();

    const animateCount = (currentTime: number) => {
      const elapsed = currentTime - startTime;
      const progress = Math.min(elapsed / duration, 1.0);
      // Ease out cubic
      const easeOut = 1 - Math.pow(1 - progress, 3);
      const current = easeOut * score;
      setDisplayScore(current);

      if (progress < 1.0) {
        requestAnimationFrame(animateCount);
      } else {
        setDisplayScore(score);
      }
    };

    requestAnimationFrame(animateCount);
  }, [score]);

  const strokeWidth = 14;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const progress = Math.min(100, Math.max(0, score));
  const strokeDashoffset = circumference - (progress / 100) * circumference;

  const normalizedLabel = label.toUpperCase();

  let colorClass = 'text-emerald-500';
  let glowClass = 'glow-teal';
  let badgeClass = 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/30';
  let Icon = ShieldCheck;

  if (normalizedLabel === 'DEFECTIVE' || score < 45) {
    colorClass = 'text-rose-500';
    glowClass = 'glow-rose';
    badgeClass = 'bg-rose-500/10 text-rose-600 dark:text-rose-400 border-rose-500/30';
    Icon = ShieldAlert;
  } else if (normalizedLabel === 'DEGRADED' || score < 70) {
    colorClass = 'text-amber-500';
    glowClass = 'glow-amber';
    badgeClass = 'bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/30';
    Icon = AlertTriangle;
  }

  return (
    <div className="flex flex-col items-center justify-center p-4">
      <div className={`relative flex items-center justify-center rounded-full ${glowClass}`} style={{ width: size, height: size }}>
        {/* SVG Circular Ring */}
        <svg className="w-full h-full transform -rotate-90" viewBox={`0 0 ${size} ${size}`}>
          {/* Background Track */}
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            strokeWidth={strokeWidth}
            className="stroke-slate-200 dark:stroke-slate-800/80 fill-none"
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

        {/* Center Score & Icon with Neon Glow */}
        <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
          <Icon className={`w-6 h-6 mb-1 ${colorClass} animate-pulse`} />
          <span className="text-3.5xl font-black font-mono tracking-tight text-slate-900 dark:text-white">
            {displayScore.toFixed(1)}
          </span>
          <span className="text-[11px] font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
            Score / 100
          </span>
        </div>
      </div>

      {/* Quality Label Badge */}
      <div className={`mt-4 px-4 py-1.5 rounded-full text-xs font-black border uppercase tracking-wider flex items-center gap-1.5 shadow-sm transition-all hover:scale-105 ${badgeClass}`}>
        <span className="w-2 h-2 rounded-full bg-current animate-ping" />
        <span>{label}</span>
      </div>

      {/* Confidence Pill */}
      <div className="mt-2.5 px-3 py-1 rounded-lg bg-slate-100 dark:bg-slate-800/60 text-xs font-medium text-slate-500 dark:text-slate-400 border border-slate-200 dark:border-slate-700/60">
        AI Confidence: <span className="font-bold text-slate-800 dark:text-slate-200 font-mono">{(confidence * 100).toFixed(1)}%</span>
      </div>
    </div>
  );
};
