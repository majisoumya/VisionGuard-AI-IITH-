import React, { useState } from 'react';
import { RefreshCw, AlertTriangle, Clock, CheckCircle, Image as ImageIcon, Play, Loader2 } from 'lucide-react';
import { Dropzone } from '../components/Dropzone';
import { QualityGauge } from '../components/QualityGauge';
import { HeatmapViewer } from '../components/HeatmapViewer';
import { ExplainabilityCard } from '../components/ExplainabilityCard';
import { StatisticsGrid } from '../components/StatisticsGrid';
import { Recommendations } from '../components/Recommendations';
import { AnalysisResult } from '../types';
import { api } from '../services/api';

export const AnalyzePage: React.FC = () => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalysisResult | null>(null);

  const handleFileSelect = (files: File[]) => {
    if (files.length > 0) {
      const file = files[0];
      setSelectedFile(file);
      setError(null);
      setResult(null);

      // Create local object URL for preview
      const url = URL.createObjectURL(file);
      setPreviewUrl(url);
    }
  };

  const handleClear = () => {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setSelectedFile(null);
    setPreviewUrl(null);
    setResult(null);
    setError(null);
  };

  const handleAnalyze = async () => {
    if (!selectedFile) return;

    setIsLoading(true);
    setError(null);

    try {
      const data = await api.analyzeImage(selectedFile);
      setResult(data);
    } catch (err: any) {
      setError(err.message || 'Failed to analyze image. Please ensure the backend server is running.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Hero Intro */}
      <div className="text-center max-w-2xl mx-auto pt-4">
        <h1 className="text-3xl sm:text-4xl font-black tracking-tight text-slate-900 dark:text-white">
          Image Quality Assessment & Explainability
        </h1>
        <p className="mt-2 text-sm sm:text-base text-slate-600 dark:text-slate-400">
          Upload any photo to evaluate optical sharpness, sensor noise, exposure balance, and localized degradations with local machine learning.
        </p>
      </div>

      {/* Upload and Control Area */}
      {!result && (
        <div className="max-w-xl mx-auto space-y-4">
          <Dropzone onFileSelect={handleFileSelect} disabled={isLoading} />

          {/* Image Selected Preview Card */}
          {selectedFile && previewUrl && (
            <div className="glass-card rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4 animate-slide-up">
              <div className="flex items-center justify-between gap-3 pb-3 border-b border-slate-200 dark:border-slate-800">
                <div className="flex items-center gap-3 overflow-hidden">
                  <div className="w-12 h-12 rounded-xl bg-slate-950 overflow-hidden shrink-0 border border-slate-200 dark:border-slate-700">
                    <img src={previewUrl} alt="Preview" className="w-full h-full object-cover" />
                  </div>
                  <div className="overflow-hidden">
                    <div className="font-bold text-sm text-slate-900 dark:text-white truncate">
                      {selectedFile.name}
                    </div>
                    <div className="text-xs text-slate-500 dark:text-slate-400">
                      {(selectedFile.size / 1024).toFixed(1)} KB • {selectedFile.type || 'image'}
                    </div>
                  </div>
                </div>

                <button
                  type="button"
                  onClick={handleClear}
                  disabled={isLoading}
                  className="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 text-xs font-semibold text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition-all disabled:opacity-50"
                >
                  Change
                </button>
              </div>

              {/* Large Image Preview with Scanning Laser */}
              <div className="relative w-full h-72 sm:h-96 rounded-xl bg-slate-950 overflow-hidden flex items-center justify-center border border-slate-200 dark:border-slate-800">
                <img
                  src={previewUrl}
                  alt="Selected preview"
                  className="max-h-full max-w-full object-contain transition-all duration-300"
                />

                {/* Scanning Laser Beam during active analysis */}
                {isLoading && <div className="laser-scanner" />}
              </div>

              {/* Action Controls */}
              <div className="pt-2">
                <button
                  type="button"
                  onClick={handleAnalyze}
                  disabled={isLoading}
                  className="relative overflow-hidden w-full px-8 py-3.5 rounded-xl bg-gradient-to-r from-teal-500 via-cyan-500 to-emerald-500 hover:from-teal-400 hover:to-emerald-400 text-white text-sm font-black tracking-wide shadow-xl shadow-teal-500/25 hover:shadow-teal-500/40 hover:scale-[1.01] active:scale-[0.99] transition-all flex items-center justify-center gap-2.5 disabled:opacity-50 disabled:cursor-not-allowed glow-teal"
                >
                  {/* Shimmer sweep effect */}
                  <span className="absolute inset-0 shimmer-sweep pointer-events-none opacity-40" />

                  {isLoading ? (
                    <>
                      <Loader2 className="w-5 h-5 animate-spin" />
                      <span>Executing Computer Vision & ML Inference...</span>
                    </>
                  ) : (
                    <>
                      <Play className="w-5 h-5 fill-white" />
                      <span>Run Complete Quality Analysis</span>
                    </>
                  )}
                </button>
              </div>
            </div>
          )}

          {/* Error Alert */}
          {error && (
            <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-700 dark:text-rose-400 flex items-start gap-3 text-xs sm:text-sm">
              <AlertTriangle className="w-5 h-5 text-rose-500 shrink-0 mt-0.5" />
              <div>
                <div className="font-bold">Analysis Error</div>
                <div className="mt-0.5">{error}</div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Analysis Results View */}
      {result && (
        <div className="space-y-6">
          {/* Top Action Bar */}
          <div className="flex items-center justify-between glass-card p-4 rounded-2xl border border-slate-200 dark:border-slate-800">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-teal-500/10 text-teal-500 flex items-center justify-center">
                <ImageIcon className="w-5 h-5" />
              </div>
              <div>
                <div className="font-bold text-sm text-slate-900 dark:text-white">
                  {result.original_filename}
                </div>
                <div className="text-xs text-slate-500 dark:text-slate-400 flex items-center gap-2 mt-0.5">
                  <span>Model: {result.model_version}</span>
                  <span>•</span>
                  <span className="flex items-center gap-1 text-teal-600 dark:text-teal-400 font-medium">
                    <Clock className="w-3 h-3" />
                    {result.processing_time_ms.toFixed(1)}ms total latency
                  </span>
                </div>
              </div>
            </div>

            <button
              onClick={handleClear}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-xs font-semibold text-slate-700 dark:text-slate-200 transition-all border border-slate-200 dark:border-slate-700"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Analyze Another Image</span>
            </button>
          </div>

          {/* Primary Assessment Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Score & Gauge Panel */}
            <div className="glass-card rounded-2xl p-6 border border-slate-200 dark:border-slate-800 flex flex-col justify-between">
              <div>
                <h3 className="font-bold text-base text-slate-900 dark:text-white mb-2">
                  Quality Score & Status
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Continuous objective visual rating computed by trained Random Forest regressor
                </p>
              </div>

              <QualityGauge
                score={result.quality_score}
                label={result.quality_label}
                confidence={result.overall_confidence}
                size={190}
              />

              <div className="pt-4 border-t border-slate-200 dark:border-slate-800 grid grid-cols-2 gap-2 text-center text-xs">
                <div className="p-2 rounded-lg bg-slate-50 dark:bg-slate-800/60">
                  <span className="text-slate-500 dark:text-slate-400 block text-[11px]">Primary Class</span>
                  <span className="font-bold text-slate-900 dark:text-white capitalize">
                    {result.explanation.model_decision?.primary_defect_class || 'Clean'}
                  </span>
                </div>
                <div className="p-2 rounded-lg bg-slate-50 dark:bg-slate-800/60">
                  <span className="text-slate-500 dark:text-slate-400 block text-[11px]">Issues Detected</span>
                  <span className="font-bold text-slate-900 dark:text-white">
                    {result.issues.length} defect{result.issues.length === 1 ? '' : 's'}
                  </span>
                </div>
              </div>
            </div>

            {/* Detected Issues Breakdown */}
            <div className="lg:col-span-2 glass-card rounded-2xl p-6 border border-slate-200 dark:border-slate-800 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-4">
                  <h3 className="font-bold text-base text-slate-900 dark:text-white">
                    Detected Quality Defect Vectors
                  </h3>
                  <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300">
                    Threshold: p ≥ 0.15
                  </span>
                </div>

                {result.issues.length === 0 ? (
                  <div className="p-6 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-center my-auto">
                    <CheckCircle className="w-8 h-8 text-emerald-500 mx-auto mb-2" />
                    <h4 className="font-bold text-sm text-emerald-800 dark:text-emerald-300">
                      Zero Major Optical Deficiencies
                    </h4>
                    <p className="text-xs text-emerald-700 dark:text-emerald-400 mt-1 max-w-md mx-auto">
                      The image successfully passed blur, noise, dynamic range, and highlight/shadow blowout evaluations.
                    </p>
                  </div>
                ) : (
                  <div className="space-y-3">
                    {result.issues.map((issue, idx) => (
                      <div
                        key={idx}
                        className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700/60 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                      >
                        <div>
                          <div className="flex items-center gap-2">
                            <span className="font-bold text-sm text-slate-900 dark:text-white capitalize">
                              {issue.type} Defect
                            </span>
                            <span
                              className={`text-[10px] uppercase font-black px-2 py-0.5 rounded ${
                                issue.severity === 'high'
                                  ? 'bg-rose-500/20 text-rose-500'
                                  : issue.severity === 'medium'
                                  ? 'bg-amber-500/20 text-amber-500'
                                  : 'bg-teal-500/20 text-teal-500'
                              }`}
                            >
                              {issue.severity} severity
                            </span>
                          </div>
                          <p className="text-xs text-slate-600 dark:text-slate-300 mt-1">
                            {issue.description}
                          </p>
                        </div>

                        <div className="flex items-center gap-4 text-right shrink-0">
                          <div>
                            <span className="text-[11px] text-slate-500 dark:text-slate-400 block">Certainty</span>
                            <span className="font-mono font-bold text-xs text-slate-900 dark:text-white">
                              {(issue.confidence * 100).toFixed(1)}%
                            </span>
                          </div>
                          <div>
                            <span className="text-[11px] text-slate-500 dark:text-slate-400 block">Metric Value</span>
                            <span className="font-mono font-bold text-xs text-teal-600 dark:text-teal-400">
                              {issue.measurement.toFixed(2)}
                            </span>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Latency Footnote */}
              {result.timing_breakdown && (
                <div className="mt-4 pt-3 border-t border-slate-200 dark:border-slate-800 flex flex-wrap gap-4 text-[11px] text-slate-500 dark:text-slate-400">
                  <span>Validation: <strong>{result.timing_breakdown.validation_ms.toFixed(1)}ms</strong></span>
                  <span>Feature Extraction: <strong>{result.timing_breakdown.feature_extraction_ms.toFixed(1)}ms</strong></span>
                  <span>ML Inference: <strong>{result.timing_breakdown.ml_inference_ms.toFixed(1)}ms</strong></span>
                  {result.timing_breakdown.heatmap_generation_ms && (
                    <span>Heatmap: <strong>{result.timing_breakdown.heatmap_generation_ms.toFixed(1)}ms</strong></span>
                  )}
                </div>
              )}
            </div>
          </div>

          {/* Spatial Heatmap Visualizer */}
          <HeatmapViewer
            originalUrl={result.image_url}
            heatmap={result.heatmap}
          />

          {/* Explainable AI Decision Rationale & Visual Diagrams */}
          <ExplainabilityCard
            explanation={result.explanation}
            statistics={result.statistics}
          />

          {/* Recommendations & Statistics Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Recommendations
              issues={result.issues}
              qualityScore={result.quality_score}
              qualityLabel={result.quality_label}
            />
            <StatisticsGrid statistics={result.statistics} />
          </div>
        </div>
      )}
    </div>
  );
};
