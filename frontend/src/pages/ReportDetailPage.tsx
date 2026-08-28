import React, { useEffect, useState } from 'react';
import {
  ArrowLeft,
  RefreshCw,
  Trash2,
  Database,
  CheckCircle,
  AlertTriangle,
  Image as ImageIcon,
} from 'lucide-react';
import { AnalysisResult } from '../types';
import { api } from '../services/api';
import { QualityGauge } from '../components/QualityGauge';
import { HeatmapViewer } from '../components/HeatmapViewer';
import { StatisticsGrid } from '../components/StatisticsGrid';
import { ExplainabilityCard } from '../components/ExplainabilityCard';
import { Recommendations } from '../components/Recommendations';

interface ReportDetailPageProps {
  analysisId: string;
  onBack: () => void;
}

export const ReportDetailPage: React.FC<ReportDetailPageProps> = ({
  analysisId,
  onBack,
}) => {
  const [report, setReport] = useState<AnalysisResult | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchDetail = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const detail = await api.getAnalysisById(analysisId);
      if (detail) {
        const normalizedIssues = (detail.issues || []).map((iss: any) => ({
          type: iss.type || iss.issue_type || 'Defect',
          severity: iss.severity || 'medium',
          confidence: iss.confidence ?? 0.8,
          measurement: iss.measurement ?? iss.score_or_measurement ?? 0.0,
          description: iss.description || '',
        }));

        const normalizedDetail: AnalysisResult = {
          ...detail,
          issues: normalizedIssues,
          statistics: detail.statistics || detail.image_statistics || {},
          explanation: detail.explanation || {
            summary: 'Assessment record retrieved from cloud database.',
            top_contributing_factors: [],
            technical_statistics: detail.statistics || detail.image_statistics || {},
          },
          heatmap: detail.heatmap || detail.heatmap_data || undefined,
        };

        setReport(normalizedDetail);
      }
    } catch (err: any) {
      console.error('Failed to load report detail:', err);
      setError(err.message || 'Failed to load report detail from Supabase Cloud.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchDetail();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, [analysisId]);

  const handleDelete = async () => {
    if (!window.confirm('Are you sure you want to permanently delete this analysis record from Supabase Cloud?')) return;
    try {
      await api.deleteAnalysis(analysisId);
      onBack();
    } catch (err) {
      console.error('Failed to delete report:', err);
    }
  };

  if (isLoading) {
    return (
      <div className="py-20 text-center space-y-4 animate-fade-in">
        <RefreshCw className="w-10 h-10 text-teal-500 animate-spin mx-auto" />
        <h3 className="text-lg font-bold text-slate-800 dark:text-slate-200">
          Loading Analysis Report from Supabase Cloud...
        </h3>
        <p className="text-xs text-slate-500 font-mono">Record ID: {analysisId}</p>
      </div>
    );
  }

  if (error || !report) {
    return (
      <div className="py-16 text-center space-y-4 glass-card rounded-3xl p-8 max-w-xl mx-auto border border-rose-500/30">
        <AlertTriangle className="w-12 h-12 text-rose-500 mx-auto" />
        <h3 className="text-lg font-bold text-slate-900 dark:text-white">
          Report Not Found or Failed to Load
        </h3>
        <p className="text-xs text-slate-500">{error || 'Could not retrieve record details.'}</p>
        <button
          onClick={onBack}
          className="px-5 py-2.5 rounded-xl bg-teal-500 text-white font-bold text-xs hover:bg-teal-600 transition-all inline-flex items-center gap-2"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Return to History Records</span>
        </button>
      </div>
    );
  }

  const isAcceptable = report.quality_label === 'ACCEPTABLE';
  const isDefective = report.quality_label === 'DEFECTIVE';

  return (
    <div className="space-y-8 animate-fade-in pb-16">
      {/* Top Breadcrumb Navigation & Action Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200 dark:border-slate-800">
        <button
          onClick={onBack}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-xs font-bold text-slate-700 dark:text-slate-200 hover:text-teal-600 dark:hover:text-teal-400 hover:border-teal-500/50 shadow-sm transition-all w-fit"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to History Records</span>
        </button>

        <div className="flex items-center gap-3">
          <div className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-teal-500/10 text-teal-600 dark:text-teal-400 text-xs font-bold border border-teal-500/20">
            <Database className="w-3.5 h-3.5" />
            <span>Supabase Cloud Record</span>
          </div>

          <button
            onClick={handleDelete}
            className="p-2 rounded-xl text-slate-400 hover:text-rose-500 hover:bg-rose-500/10 border border-transparent hover:border-rose-500/30 transition-all"
            title="Delete this analysis record"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Main Report Header Card */}
      <div className="glass-card rounded-3xl p-6 sm:p-8 border border-slate-200 dark:border-slate-800 shadow-xl flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
        <div className="flex items-start gap-4">
          <div className="w-16 h-16 rounded-2xl bg-teal-500/10 text-teal-600 dark:text-teal-400 flex items-center justify-center shrink-0 border border-teal-500/20 shadow-inner">
            <ImageIcon className="w-8 h-8" />
          </div>
          <div>
            <div className="flex flex-wrap items-center gap-3">
              <h1 className="text-xl sm:text-2xl font-black text-slate-900 dark:text-white">
                {report.original_filename}
              </h1>
              <span
                className={`px-3 py-1 rounded-full text-xs font-black uppercase tracking-wider border ${
                  isAcceptable
                    ? 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/30'
                    : isDefective
                    ? 'bg-rose-500/10 text-rose-600 dark:text-rose-400 border-rose-500/30'
                    : 'bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/30'
                }`}
              >
                {report.quality_label}
              </span>
            </div>

            <div className="flex flex-wrap items-center gap-3 text-xs text-slate-500 dark:text-slate-400 mt-2">
              <span className="font-mono bg-slate-100 dark:bg-slate-800 px-2 py-0.5 rounded">
                {(report as any).image_width || 640}x{(report as any).image_height || 480}
              </span>
              <span>•</span>
              <span>Model: <strong className="text-slate-700 dark:text-slate-300">{report.model_version}</strong></span>
              <span>•</span>
              <span>Latency: <strong className="text-teal-600 dark:text-teal-400 font-mono">{report.processing_time_ms.toFixed(1)}ms</strong></span>
              <span>•</span>
              <span className="font-mono text-[11px] text-slate-400">UUID: {report.id}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Top Overview Grid: Gauge + Detected Defect Issues */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Quality Score Gauge */}
        <div className="glass-card rounded-3xl p-6 border border-slate-200 dark:border-slate-800 flex flex-col items-center justify-center text-center">
          <QualityGauge
            score={report.quality_score}
            label={report.quality_label}
            confidence={report.overall_confidence}
            size={190}
          />
        </div>

        {/* Detected Issues List */}
        <div className="lg:col-span-2 glass-card rounded-3xl p-6 border border-slate-200 dark:border-slate-800 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-bold text-base text-slate-900 dark:text-white flex items-center gap-2">
                <span>Detected Defect Issues</span>
                <span className="px-2.5 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-xs font-bold text-slate-600 dark:text-slate-400">
                  {report.issues.length} defect{report.issues.length === 1 ? '' : 's'}
                </span>
              </h3>
            </div>

            {report.issues.length === 0 ? (
              <div className="p-4 rounded-2xl bg-emerald-500/10 border border-emerald-500/20 text-xs font-semibold text-emerald-700 dark:text-emerald-300 flex items-center gap-3">
                <CheckCircle className="w-5 h-5 text-emerald-500 shrink-0" />
                <span>Zero major optical defects detected. Image meets high quality standards.</span>
              </div>
            ) : (
              <div className="space-y-3">
                {report.issues.map((iss, i) => (
                  <div
                    key={i}
                    className="p-3.5 rounded-2xl bg-slate-50 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-700/60 text-xs flex flex-col sm:flex-row sm:items-center justify-between gap-2"
                  >
                    <div>
                      <div className="font-bold capitalize text-slate-900 dark:text-white flex items-center gap-2">
                        <span>{iss.type} Defect</span>
                        <span
                          className={`text-[9px] uppercase font-black px-2 py-0.5 rounded ${
                            iss.severity === 'high'
                              ? 'bg-rose-500/20 text-rose-500'
                              : iss.severity === 'medium'
                              ? 'bg-amber-500/20 text-amber-500'
                              : 'bg-teal-500/20 text-teal-500'
                          }`}
                        >
                          {iss.severity}
                        </span>
                      </div>
                      {iss.description && (
                        <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
                          {iss.description}
                        </p>
                      )}
                    </div>

                    <div className="flex items-center gap-4 shrink-0 font-mono text-right">
                      <div>
                        <span className="text-[10px] text-slate-400 block">Confidence</span>
                        <span className="font-bold text-slate-800 dark:text-slate-200">
                          {(iss.confidence * 100).toFixed(1)}%
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Decision Summary */}
          {report.explanation?.summary && (
            <div className="mt-4 p-4 rounded-2xl bg-teal-500/10 border border-teal-500/20 text-xs text-slate-800 dark:text-slate-200 leading-relaxed font-medium">
              {report.explanation.summary}
            </div>
          )}
        </div>
      </div>

      {/* Spatial Degradation Heatmap & Problem Localization */}
      <div className="rounded-3xl border border-slate-200 dark:border-slate-800 overflow-hidden shadow-lg">
        <HeatmapViewer
          originalUrl={`/api/v1/analyses/media/${report.stored_filename}`}
          heatmap={report.heatmap}
        />
      </div>

      {/* Visual Intelligence & Explainable AI (6-Axis Spider Radar, Donut, Physical Attribution) */}
      <ExplainabilityCard
        explanation={report.explanation}
        statistics={report.statistics || (report as any).image_statistics}
      />

      {/* Actionable Recommendations & Full Physical Measurements Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <Recommendations
          issues={report.issues}
          qualityScore={report.quality_score}
          qualityLabel={report.quality_label}
        />
        <StatisticsGrid
          statistics={report.statistics || (report as any).image_statistics}
        />
      </div>
    </div>
  );
};
