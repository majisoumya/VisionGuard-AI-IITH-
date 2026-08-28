import React from 'react';
import { Brain, ArrowUpRight, ArrowDownRight, CheckCircle2, Cpu, BarChart2 } from 'lucide-react';
import { ExplanationPayload } from '../types';
import { OpticalRadarChart } from './OpticalRadarChart';
import { ProbabilityDonutChart } from './ProbabilityDonutChart';

interface ExplainabilityCardProps {
  explanation?: ExplanationPayload;
  statistics?: Record<string, number>;
}

export const ExplainabilityCard: React.FC<ExplainabilityCardProps> = ({ explanation, statistics }) => {
  if (!explanation) return null;

  const classProbabilities = explanation.model_decision?.class_probabilities || {};
  const primaryClass = explanation.model_decision?.primary_defect_class || 'clean';
  const confidence = explanation.model_decision?.classification_confidence || 1.0;

  return (
    <div className="glass-card rounded-2xl p-6 border border-slate-200 dark:border-slate-800 space-y-6">
      {/* Top Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-200 dark:border-slate-800">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-teal-500/10 text-teal-500 flex items-center justify-center shadow-inner">
            <Brain className="w-5 h-5" />
          </div>
          <div>
            <h3 className="font-bold text-base text-slate-900 dark:text-white">
              Visual Intelligence & Explainable AI (XAI)
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Multi-dimensional optical radar, probability distribution & physical factor attribution
            </p>
          </div>
        </div>

        <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-slate-100 dark:bg-slate-800 text-xs font-semibold text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700 w-fit">
          <Cpu className="w-3.5 h-3.5 text-teal-500" />
          <span>Local Dual-Head ML</span>
        </div>
      </div>

      {/* Decision Summary Banner */}
      <div className="p-4 rounded-xl bg-gradient-to-r from-teal-500/15 via-emerald-500/10 to-transparent border border-teal-500/30">
        <p className="text-xs sm:text-sm text-slate-800 dark:text-slate-200 leading-relaxed font-medium">
          {explanation.summary}
        </p>
      </div>

      {/* Visual Diagrams Grid: Radar Spider Chart + Probability Donut Chart */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 p-4 rounded-2xl bg-slate-50/50 dark:bg-slate-800/40 border border-slate-200/80 dark:border-slate-700/60">
        {/* Left: 6-Axis Optical Quality Radar Chart */}
        <div className="flex flex-col items-center justify-center">
          <OpticalRadarChart statistics={statistics || explanation.technical_statistics} size={280} />
        </div>

        {/* Right: ML Class Probability Donut Chart */}
        <div className="flex flex-col justify-center border-t lg:border-t-0 lg:border-l border-slate-200 dark:border-slate-700/60 pt-4 lg:pt-0 lg:pl-6">
          <ProbabilityDonutChart
            probabilities={classProbabilities}
            primaryClass={primaryClass}
            confidence={confidence}
            size={180}
          />
        </div>
      </div>

      {/* Top Contributing Factors Breakdown (Visual Bar Graph) */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h4 className="text-xs font-bold text-slate-700 dark:text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
            <BarChart2 className="w-4 h-4 text-teal-500" />
            Physical Feature Attribution & Impact Ranking
          </h4>
          <span className="text-[11px] text-slate-500 dark:text-slate-400">
            Weighted by Random Forest Gini Importance
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
          {explanation.top_contributing_factors.map((factor, idx) => {
            const isSuppressed = factor.direction === 'suppressed';
            const isElevated = factor.direction === 'elevated';
            const maxImpact = Math.max(...explanation.top_contributing_factors.map(f => f.impact_score), 15);
            const barWidthPercent = Math.min(100, Math.max(8, (factor.impact_score / maxImpact) * 100));

            let barGradient = 'from-teal-500 to-emerald-400';
            let badgeStyle = 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/30';
            if (isSuppressed) {
              barGradient = 'from-amber-500 to-orange-400';
              badgeStyle = 'bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/30';
            } else if (isElevated) {
              barGradient = 'from-rose-500 to-red-400';
              badgeStyle = 'bg-rose-500/10 text-rose-600 dark:text-rose-400 border-rose-500/30';
            }

            return (
              <div
                key={idx}
                className="p-4 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 hover:border-teal-500/40 hover:shadow-md transition-all flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-start justify-between gap-2 mb-2">
                    <div>
                      <div className="font-bold text-sm text-slate-900 dark:text-white">
                        {factor.user_label}
                      </div>
                      <div className="text-[10px] uppercase font-bold text-slate-400 tracking-wider mt-0.5">
                        Domain: {factor.meaning.replace('_', ' ')}
                      </div>
                    </div>

                    <div className="text-right shrink-0">
                      <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider border inline-flex items-center gap-1 ${badgeStyle}`}>
                        {isSuppressed && <ArrowDownRight className="w-3 h-3" />}
                        {isElevated && <ArrowUpRight className="w-3 h-3" />}
                        {!isSuppressed && !isElevated && <CheckCircle2 className="w-3 h-3" />}
                        <span>{factor.direction}</span>
                      </span>
                    </div>
                  </div>

                  {/* Measured vs Nominal values comparison */}
                  <div className="flex items-center justify-between text-xs py-1.5 px-2.5 rounded-lg bg-slate-50 dark:bg-slate-800/60 my-2 font-mono">
                    <span className="text-slate-500 dark:text-slate-400 text-[11px]">
                      Measured: <strong className="text-slate-900 dark:text-white">{factor.measured_value.toFixed(2)}</strong> {factor.unit}
                    </span>
                    <span className="text-slate-400 text-[11px]">
                      Target: {factor.reference_nominal_value.toFixed(1)}
                    </span>
                  </div>

                  {/* Impact Progress Bar */}
                  <div className="space-y-1 my-2">
                    <div className="flex items-center justify-between text-[10px] font-bold">
                      <span className="text-slate-500">Decision Impact Power</span>
                      <span className="text-teal-600 dark:text-teal-400 font-mono">
                        {(factor.importance * 100).toFixed(1)}% ML Weight
                      </span>
                    </div>
                    <div className="w-full bg-slate-200 dark:bg-slate-800 h-2 rounded-full overflow-hidden">
                      <div
                        className={`bg-gradient-to-r ${barGradient} h-full rounded-full transition-all duration-1000`}
                        style={{ width: `${barWidthPercent}%` }}
                      />
                    </div>
                  </div>
                </div>

                <p className="text-xs text-slate-600 dark:text-slate-300 mt-2 leading-relaxed">
                  {factor.user_friendly_explanation}
                </p>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
