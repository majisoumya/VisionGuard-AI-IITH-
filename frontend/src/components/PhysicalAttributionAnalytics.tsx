import React, { useState } from 'react';
import {
  ChevronUp,
  ChevronDown,
  TrendingUp,
  Focus,
  Sun,
  Palette,
  Activity,
  Layers,
  Maximize2,
  Minimize2,
} from 'lucide-react';
import { ContributingFactor } from '../types';

interface PhysicalAttributionAnalyticsProps {
  factors: ContributingFactor[];
}

type SortField = 'impact' | 'importance' | 'delta';
type SortOrder = 'desc' | 'asc';

export const PhysicalAttributionAnalytics: React.FC<PhysicalAttributionAnalyticsProps> = ({
  factors = [],
}) => {
  const [expandedIds, setExpandedIds] = useState<Record<number, boolean>>({ 0: true, 1: true });
  const [sortField, setSortField] = useState<SortField>('impact');
  const [sortOrder, setSortOrder] = useState<SortOrder>('desc');
  const [filterDirection, setFilterDirection] = useState<'all' | 'elevated' | 'suppressed'>('all');

  if (!factors || factors.length === 0) {
    return null;
  }

  // Calculate high-level analytics KPIs
  const totalGiniWeight = factors.reduce((sum, f) => sum + (f.importance || 0), 0);
  const primaryDriver = factors.reduce((prev, curr) =>
    (curr.impact_score || 0) > (prev.impact_score || 0) ? curr : prev, factors[0]);

  // Helper to get domain-specific icon
  const getDomainIcon = (meaning: string) => {
    const m = (meaning || '').toLowerCase();
    if (m.includes('sharpness') || m.includes('focus')) return <Focus className="w-4 h-4 text-cyan-500" />;
    if (m.includes('exposure') || m.includes('shadow') || m.includes('bright')) return <Sun className="w-4 h-4 text-amber-500" />;
    if (m.includes('color')) return <Palette className="w-4 h-4 text-indigo-500" />;
    if (m.includes('noise') || m.includes('snr')) return <Activity className="w-4 h-4 text-rose-500" />;
    return <Layers className="w-4 h-4 text-emerald-500" />;
  };

  // Helper to calculate percentage delta vs baseline
  const getDeltaInfo = (measured: number, nominal: number) => {
    const delta = measured - nominal;
    let pct = 0;
    if (nominal !== 0) {
      pct = ((measured - nominal) / nominal) * 100;
    } else {
      pct = measured > 0 ? measured * 100 : 0;
    }
    const isPositive = delta >= 0;
    const sign = isPositive ? '+' : '';
    return {
      delta,
      pct,
      formattedDelta: `${sign}${delta.toFixed(2)}`,
      formattedPct: `${sign}${pct.toFixed(1)}%`,
      isPositive,
    };
  };

  // Toggle single item accordion
  const toggleExpand = (idx: number) => {
    setExpandedIds(prev => ({ ...prev, [idx]: !prev[idx] }));
  };

  // Expand / Collapse all
  const expandAll = () => {
    const all: Record<number, boolean> = {};
    factors.forEach((_, idx) => { all[idx] = true; });
    setExpandedIds(all);
  };

  const collapseAll = () => {
    setExpandedIds({});
  };

  // Filter factors
  const filteredFactors = factors.filter(f => {
    if (filterDirection === 'elevated') return f.direction === 'elevated';
    if (filterDirection === 'suppressed') return f.direction === 'suppressed';
    return true;
  });

  // Sort factors with Up/Down order
  const sortedFactors = [...filteredFactors].sort((a, b) => {
    let valA = 0;
    let valB = 0;
    if (sortField === 'impact') {
      valA = a.impact_score || 0;
      valB = b.impact_score || 0;
    } else if (sortField === 'importance') {
      valA = a.importance || 0;
      valB = b.importance || 0;
    } else if (sortField === 'delta') {
      valA = Math.abs(a.measured_value - a.reference_nominal_value);
      valB = Math.abs(b.measured_value - b.reference_nominal_value);
    }
    return sortOrder === 'desc' ? valB - valA : valA - valB;
  });

  return (
    <div className="space-y-5">
      {/* 1. Analytics KPI & Filter/Sort Controls Header */}
      <div className="glass-card rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 pb-4 border-b border-slate-200 dark:border-slate-800">
          <div>
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-xl bg-teal-500/10 text-teal-500 flex items-center justify-center">
                <TrendingUp className="w-4 h-4" />
              </div>
              <h4 className="text-sm font-black text-slate-900 dark:text-white uppercase tracking-wider">
                Physical Feature Attribution & Diagnostic Vectors
              </h4>
            </div>
            <div className="flex flex-wrap items-center gap-2 text-xs text-slate-500 dark:text-slate-400 mt-1">
              <span>Primary Driver: <strong className="text-teal-600 dark:text-teal-400">{primaryDriver?.user_label}</strong></span>
              <span>•</span>
              <span>Total Gini Weight: <strong className="text-slate-800 dark:text-slate-200 font-mono">{(totalGiniWeight * 100).toFixed(1)}%</strong></span>
            </div>
          </div>

          {/* Quick Expand / Collapse Controls */}
          <div className="flex items-center gap-2">
            <button
              onClick={expandAll}
              className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-xs font-bold text-slate-700 dark:text-slate-300 transition-all border border-slate-200 dark:border-slate-700"
              title="Expand All Cards"
            >
              <Maximize2 className="w-3 h-3 text-teal-500" />
              <span>Expand All</span>
            </button>

            <button
              onClick={collapseAll}
              className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-xs font-bold text-slate-700 dark:text-slate-300 transition-all border border-slate-200 dark:border-slate-700"
              title="Collapse All Cards"
            >
              <Minimize2 className="w-3 h-3 text-slate-400" />
              <span>Collapse All</span>
            </button>
          </div>
        </div>

        {/* 2. Interactive Sort & Filter Bar with UP/DOWN Controls */}
        <div className="flex flex-wrap items-center justify-between gap-3 text-xs">
          {/* Direction Filter Pills */}
          <div className="flex items-center gap-1.5 p-1 rounded-xl bg-slate-100 dark:bg-slate-800/80 border border-slate-200 dark:border-slate-700">
            <button
              onClick={() => setFilterDirection('all')}
              className={`px-3 py-1 rounded-lg font-bold transition-all ${
                filterDirection === 'all'
                  ? 'bg-white dark:bg-teal-500/20 text-teal-700 dark:text-teal-300 shadow-sm border border-slate-200 dark:border-teal-500/30'
                  : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
              }`}
            >
              All ({factors.length})
            </button>
            <button
              onClick={() => setFilterDirection('elevated')}
              className={`px-3 py-1 rounded-lg font-bold transition-all ${
                filterDirection === 'elevated'
                  ? 'bg-rose-500/10 text-rose-600 dark:text-rose-400 shadow-sm border border-rose-500/30'
                  : 'text-slate-600 dark:text-slate-400 hover:text-rose-500'
              }`}
            >
              Elevated Only
            </button>
            <button
              onClick={() => setFilterDirection('suppressed')}
              className={`px-3 py-1 rounded-lg font-bold transition-all ${
                filterDirection === 'suppressed'
                  ? 'bg-amber-500/10 text-amber-600 dark:text-amber-400 shadow-sm border border-amber-500/30'
                  : 'text-slate-600 dark:text-slate-400 hover:text-amber-500'
              }`}
            >
              Suppressed Only
            </button>
          </div>

          {/* Sort Field & Up/Down Direction Controls */}
          <div className="flex items-center gap-2">
            <span className="text-slate-400 font-medium hidden sm:inline">Sort By:</span>
            <div className="flex items-center gap-1 p-1 rounded-xl bg-slate-100 dark:bg-slate-800/80 border border-slate-200 dark:border-slate-700">
              <button
                onClick={() => setSortField('impact')}
                className={`px-2.5 py-1 rounded-lg font-bold transition-all ${
                  sortField === 'impact'
                    ? 'bg-white dark:bg-teal-500/20 text-teal-700 dark:text-teal-300 shadow-sm'
                    : 'text-slate-500 hover:text-slate-900 dark:hover:text-white'
                }`}
              >
                Decision Impact
              </button>
              <button
                onClick={() => setSortField('importance')}
                className={`px-2.5 py-1 rounded-lg font-bold transition-all ${
                  sortField === 'importance'
                    ? 'bg-white dark:bg-teal-500/20 text-teal-700 dark:text-teal-300 shadow-sm'
                    : 'text-slate-500 hover:text-slate-900 dark:hover:text-white'
                }`}
              >
                ML Gini Weight
              </button>
              <button
                onClick={() => setSortField('delta')}
                className={`px-2.5 py-1 rounded-lg font-bold transition-all ${
                  sortField === 'delta'
                    ? 'bg-white dark:bg-teal-500/20 text-teal-700 dark:text-teal-300 shadow-sm'
                    : 'text-slate-500 hover:text-slate-900 dark:hover:text-white'
                }`}
              >
                Absolute Deviation (Δ)
              </button>

              {/* Up/Down Toggle Button */}
              <button
                onClick={() => setSortOrder(prev => (prev === 'desc' ? 'asc' : 'desc'))}
                className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-teal-500 text-white font-black hover:bg-teal-600 transition-all ml-1 shadow-sm"
                title={sortOrder === 'desc' ? 'Switch to Ascending (Low to High ▲)' : 'Switch to Descending (High to Low ▼)'}
              >
                {sortOrder === 'desc' ? (
                  <>
                    <span>High → Low</span>
                    <ChevronDown className="w-3.5 h-3.5" />
                  </>
                ) : (
                  <>
                    <span>Low → High</span>
                    <ChevronUp className="w-3.5 h-3.5" />
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* 3. VERTICAL STACKED FEATURE ATTRIBUTION LIST */}
      <div className="space-y-4">
        {sortedFactors.map((factor, idx) => {
          const isExpanded = expandedIds[idx] ?? false;
          const { formattedDelta, formattedPct } = getDeltaInfo(
            factor.measured_value,
            factor.reference_nominal_value
          );

          const isSuppressed = factor.direction === 'suppressed';
          const isElevated = factor.direction === 'elevated';
          const giniPct = (factor.importance || 0) * 100;
          const maxImpact = Math.max(...factors.map(f => f.impact_score || 0), 15);
          const barWidthPercent = Math.min(100, Math.max(10, ((factor.impact_score || 0) / maxImpact) * 100));

          let barColor = 'bg-gradient-to-r from-teal-500 to-emerald-400';
          let badgeColor = 'bg-teal-500/10 text-teal-600 dark:text-teal-400 border-teal-500/30';
          let deltaColor = 'text-teal-600 dark:text-teal-400 bg-teal-500/10 border-teal-500/20';

          if (isSuppressed) {
            barColor = 'bg-gradient-to-r from-amber-500 to-orange-400';
            badgeColor = 'bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/30';
            deltaColor = 'text-amber-600 dark:text-amber-400 bg-amber-500/10 border-amber-500/20';
          } else if (isElevated) {
            barColor = 'bg-gradient-to-r from-rose-500 to-red-400';
            badgeColor = 'bg-rose-500/10 text-rose-600 dark:text-rose-400 border-rose-500/30';
            deltaColor = 'text-rose-600 dark:text-rose-400 bg-rose-500/10 border-rose-500/20';
          }

          return (
            <div
              key={idx}
              className="glass-card rounded-2xl border border-slate-200 dark:border-slate-800 hover:border-teal-500/50 shadow-md transition-all overflow-hidden"
            >
              {/* Vertical Card Header (Clickable Accordion Row with Up/Down Chevron) */}
              <div
                onClick={() => toggleExpand(idx)}
                className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4 cursor-pointer select-none bg-white/60 dark:bg-slate-900/60 hover:bg-slate-50 dark:hover:bg-slate-800/40 transition-colors"
              >
                {/* Left: Domain Icon & Factor Name */}
                <div className="flex items-center gap-3.5">
                  <div className="w-10 h-10 rounded-xl bg-slate-100 dark:bg-slate-800 flex items-center justify-center shrink-0 border border-slate-200 dark:border-slate-700 shadow-sm">
                    {getDomainIcon(factor.meaning)}
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <h5 className="font-bold text-sm sm:text-base text-slate-900 dark:text-white">
                        {factor.user_label}
                      </h5>
                      <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider border ${badgeColor}`}>
                        {factor.direction}
                      </span>
                    </div>
                    <span className="text-[11px] text-slate-400 uppercase font-bold tracking-wide mt-0.5 block">
                      Domain: {factor.meaning.replace('_', ' ')}
                    </span>
                  </div>
                </div>

                {/* Right: Metrics & Accordion Up/Down Toggle Button */}
                <div className="flex items-center justify-between sm:justify-end gap-3 font-mono">
                  {/* Delta deviation badge */}
                  <span className={`px-3 py-1 rounded-xl text-xs font-bold border ${deltaColor}`}>
                    Δ: {formattedDelta} ({formattedPct})
                  </span>

                  {/* Gini Weight Badge */}
                  <span className="px-2.5 py-1 rounded-xl bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 text-xs font-bold border border-slate-200 dark:border-slate-700">
                    {giniPct.toFixed(1)}% Weight
                  </span>

                  {/* Up / Down Accordion Indicator */}
                  <button
                    className="p-1.5 rounded-lg text-slate-400 hover:text-teal-500 hover:bg-slate-200 dark:hover:bg-slate-700 transition-all shrink-0"
                    title={isExpanded ? 'Collapse row ▲' : 'Expand row ▼'}
                  >
                    {isExpanded ? (
                      <ChevronUp className="w-5 h-5 text-teal-500" />
                    ) : (
                      <ChevronDown className="w-5 h-5 text-slate-400" />
                    )}
                  </button>
                </div>
              </div>

              {/* Visual Progress Bar (Always Visible Across the Row) */}
              <div className="px-5 pb-4">
                <div className="flex items-center justify-between text-[11px] font-mono text-slate-500 dark:text-slate-400 pb-1.5">
                  <span>
                    Measured: <strong className="text-slate-900 dark:text-white">{factor.measured_value.toFixed(2)}</strong> {factor.unit}
                  </span>
                  <span>
                    Baseline Target: <strong className="text-slate-700 dark:text-slate-300">{factor.reference_nominal_value.toFixed(1)}</strong> {factor.unit}
                  </span>
                </div>
                <div className="w-full bg-slate-100 dark:bg-slate-800 h-2.5 rounded-full overflow-hidden p-0.5">
                  <div
                    className={`h-full rounded-full transition-all duration-700 ${barColor}`}
                    style={{ width: `${barWidthPercent}%` }}
                  />
                </div>
              </div>

              {/* Expandable Deep Diagnostic Panel (Triggered by Up/Down Chevron) */}
              {isExpanded && (
                <div className="px-5 pb-5 pt-3 border-t border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/30 space-y-3 animate-fade-in">
                  <div className="p-4 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800/80 space-y-2.5 shadow-sm">
                    <div className="flex items-center justify-between text-xs pb-2 border-b border-slate-100 dark:border-slate-800">
                      <span className="font-bold text-slate-900 dark:text-white">Diagnostic Rationale & Physical Analysis:</span>
                      <span className="text-slate-400 font-mono">Impact Score: {factor.impact_score.toFixed(1)} / 100</span>
                    </div>

                    <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                      {factor.user_friendly_explanation}
                    </p>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};
