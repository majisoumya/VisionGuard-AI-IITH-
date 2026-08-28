import React from 'react';
import { Brain, Cpu } from 'lucide-react';
import { ExplanationPayload } from '../types';
import { OpticalRadarChart } from './OpticalRadarChart';
import { ProbabilityDonutChart } from './ProbabilityDonutChart';
import { PhysicalAttributionAnalytics } from './PhysicalAttributionAnalytics';

interface ExplainabilityCardProps {
  explanation?: ExplanationPayload;
  statistics?: Record<string, number>;
}

export const ExplainabilityCard: React.FC<ExplainabilityCardProps> = ({ explanation, statistics }) => {
  if (!explanation) return null;

  const classProbabilities = explanation.model_decision?.class_probabilities || {};
  const primaryClass = explanation.model_decision?.primary_defect_class || 'clean';
  const confidence = explanation.model_decision?.classification_confidence || 1.0;
  const factors = Array.isArray(explanation.top_contributing_factors) ? explanation.top_contributing_factors : [];

  return (
    <div className="glass-card rounded-3xl p-6 sm:p-8 border border-slate-200 dark:border-slate-800 space-y-8 shadow-xl">
      {/* Top Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-5 border-b border-slate-200 dark:border-slate-800">
        <div className="flex items-center gap-3.5">
          <div className="w-12 h-12 rounded-2xl bg-teal-500/10 text-teal-600 dark:text-teal-400 flex items-center justify-center shadow-inner border border-teal-500/20">
            <Brain className="w-6 h-6" />
          </div>
          <div>
            <h3 className="font-black text-lg text-slate-900 dark:text-white">
              Visual Intelligence & Explainable AI (XAI) Suite
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              6-Axis Optical Radar, Defect Probability Donut & Deep Physical Metric Analytics
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 px-3.5 py-1.5 rounded-xl bg-slate-100 dark:bg-slate-800 text-xs font-bold text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700 w-fit shadow-sm">
          <Cpu className="w-4 h-4 text-teal-500" />
          <span>Local Dual-Head ML Models (150 Trees Each)</span>
        </div>
      </div>

      {/* Decision Summary Banner */}
      <div className="p-5 rounded-2xl bg-gradient-to-r from-teal-500/15 via-emerald-500/10 to-transparent border border-teal-500/30 shadow-sm">
        <p className="text-xs sm:text-sm text-slate-800 dark:text-slate-200 leading-relaxed font-medium">
          {explanation.summary}
        </p>
      </div>

      {/* Visual Diagrams Grid: Radar Spider Chart + Probability Donut Chart */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 p-6 rounded-3xl bg-slate-50/60 dark:bg-slate-800/40 border border-slate-200/80 dark:border-slate-700/60 shadow-inner">
        {/* Left: 6-Axis Optical Quality Radar Chart */}
        <div className="flex flex-col items-center justify-center">
          <OpticalRadarChart statistics={statistics || explanation.technical_statistics} size={300} />
        </div>

        {/* Right: ML Class Probability Donut Chart */}
        <div className="flex flex-col justify-center border-t lg:border-t-0 lg:border-l border-slate-200 dark:border-slate-700/60 pt-6 lg:pt-0 lg:pl-8">
          <ProbabilityDonutChart
            probabilities={classProbabilities}
            primaryClass={primaryClass}
            confidence={confidence}
            size={200}
          />
        </div>
      </div>

      {/* Comprehensive Physical Feature Attribution & Diagnostic Analytics Suite */}
      <PhysicalAttributionAnalytics factors={factors} />
    </div>
  );
};
