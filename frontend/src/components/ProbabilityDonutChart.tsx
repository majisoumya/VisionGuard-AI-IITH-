import React from 'react';
import { PieChart } from 'lucide-react';

interface ProbabilityDonutChartProps {
  probabilities?: Record<string, number>;
  primaryClass?: string;
  confidence?: number;
  size?: number;
}

export const ProbabilityDonutChart: React.FC<ProbabilityDonutChartProps> = ({
  probabilities = {},
  primaryClass = 'clean',
  confidence = 1.0,
  size = 200,
}) => {
  const classColors: Record<string, { fill: string; stroke: string; label: string; text: string }> = {
    clean: { fill: '#10b981', stroke: '#059669', label: 'Clean / Pristine', text: 'text-emerald-500' },
    blur: { fill: '#06b6d4', stroke: '#0891b2', label: 'Defocus Blur', text: 'text-cyan-500' },
    noise: { fill: '#f43f5e', stroke: '#e11d48', label: 'Sensor Noise', text: 'text-rose-500' },
    underexposure: { fill: '#6366f1', stroke: '#4f46e5', label: 'Underexposure', text: 'text-indigo-500' },
    overexposure: { fill: '#f59e0b', stroke: '#d97706', label: 'Overexposure', text: 'text-amber-500' },
    severe_degradation: { fill: '#a855f7', stroke: '#9333ea', label: 'Severe Degradation', text: 'text-purple-500' },
  };

  const entries = Object.entries(probabilities).map(([cls, prob]) => ({
    cls,
    prob: Math.max(0, prob),
    color: classColors[cls] || { fill: '#94a3b8', stroke: '#64748b', label: cls, text: 'text-slate-400' },
  }));

  const total = entries.reduce((acc, curr) => acc + curr.prob, 0) || 1.0;

  // Generate SVG Arc Segments
  const strokeWidth = 24;
  const radius = (size - strokeWidth) / 2;
  const center = size / 2;
  const circumference = 2 * Math.PI * radius;

  let accumulatedAngle = 0;
  const segments = entries.map((entry) => {
    const fraction = entry.prob / total;
    const strokeDasharray = `${fraction * circumference} ${circumference}`;
    const strokeDashoffset = -accumulatedAngle * circumference;
    accumulatedAngle += fraction;

    return {
      ...entry,
      strokeDasharray,
      strokeDashoffset,
      fraction,
    };
  });

  return (
    <div className="flex flex-col items-center p-3 w-full">
      <div className="flex items-center justify-between w-full mb-3">
        <h4 className="text-xs font-bold text-slate-700 dark:text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
          <PieChart className="w-4 h-4 text-teal-500" />
          ML Class Probability Distribution
        </h4>
        <span className="text-[11px] font-semibold text-teal-600 dark:text-teal-400">
          6-Class Classifier
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 items-center w-full">
        {/* Donut Circle SVG */}
        <div className="relative flex items-center justify-center mx-auto" style={{ width: size, height: size }}>
          <svg width={size} height={size} className="transform -rotate-90">
            {/* Background Base Ring */}
            <circle
              cx={center}
              cy={center}
              r={radius}
              strokeWidth={strokeWidth}
              className="stroke-slate-100 dark:stroke-slate-800/80 fill-none"
            />

            {/* Colored Segment Arcs */}
            {segments.map((seg, idx) => (
              <circle
                key={idx}
                cx={center}
                cy={center}
                r={radius}
                strokeWidth={strokeWidth}
                strokeDasharray={seg.strokeDasharray}
                strokeDashoffset={seg.strokeDashoffset}
                stroke={seg.color.fill}
                strokeLinecap="butt"
                className="fill-none transition-all duration-700 hover:opacity-80"
              />
            ))}
          </svg>

          {/* Center Info Badge */}
          <div className="absolute inset-0 flex flex-col items-center justify-center text-center p-2">
            <span className="text-[10px] uppercase font-bold tracking-wider text-slate-400">
              Primary Class
            </span>
            <span className="text-sm font-black capitalize text-slate-900 dark:text-white mt-0.5">
              {primaryClass.replace('_', ' ')}
            </span>
            <span className="text-xs font-mono font-bold text-teal-600 dark:text-teal-400">
              {(confidence * 100).toFixed(1)}%
            </span>
          </div>
        </div>

        {/* Legend Breakdown Bars */}
        <div className="space-y-2 w-full">
          {entries.map((item, idx) => {
            const isPrimary = item.cls === primaryClass;
            const percent = (item.prob * 100).toFixed(1);

            return (
              <div
                key={idx}
                className={`p-2 rounded-xl transition-all ${
                  isPrimary
                    ? 'bg-slate-100 dark:bg-slate-800/90 border border-teal-500/40 shadow-sm'
                    : 'bg-slate-50/50 dark:bg-slate-800/30 border border-slate-200/50 dark:border-slate-800/50'
                }`}
              >
                <div className="flex items-center justify-between text-xs mb-1">
                  <div className="flex items-center gap-1.5">
                    <span
                      className="w-2.5 h-2.5 rounded-full"
                      style={{ backgroundColor: item.color.fill }}
                    />
                    <span className={`font-semibold ${isPrimary ? 'text-slate-900 dark:text-white font-bold' : 'text-slate-600 dark:text-slate-400'}`}>
                      {item.color.label}
                    </span>
                    {isPrimary && (
                      <span className="text-[9px] font-black uppercase px-1.5 py-0.2 rounded bg-teal-500/20 text-teal-600 dark:text-teal-300">
                        Top
                      </span>
                    )}
                  </div>
                  <span className="font-mono font-bold text-slate-700 dark:text-slate-300">
                    {percent}%
                  </span>
                </div>

                {/* Mini Bar */}
                <div className="w-full bg-slate-200 dark:bg-slate-700 h-1.5 rounded-full overflow-hidden">
                  <div
                    className="h-full rounded-full transition-all duration-700"
                    style={{
                      width: `${Math.max(2, item.prob * 100)}%`,
                      backgroundColor: item.color.fill,
                    }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
