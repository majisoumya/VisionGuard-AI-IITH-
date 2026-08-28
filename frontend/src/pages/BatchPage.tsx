import React, { useState } from 'react';
import { Layers, RefreshCw, AlertTriangle, Clock, Trash2, Sparkles } from 'lucide-react';
import { Dropzone } from '../components/Dropzone';
import { BatchAnalysisResponse } from '../types';
import { api } from '../services/api';

export const BatchPage: React.FC = () => {
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [generateHeatmaps, setGenerateHeatmaps] = useState<boolean>(true);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [batchResponse, setBatchResponse] = useState<BatchAnalysisResponse | null>(null);
  const [expandedItem, setExpandedItem] = useState<number | null>(null);

  const handleFilesSelect = (files: File[]) => {
    setSelectedFiles(prev => {
      const combined = [...prev, ...files];
      return combined.slice(0, 20); // Cap at 20 files
    });
    setError(null);
  };

  const handleRemoveFile = (index: number) => {
    setSelectedFiles(prev => prev.filter((_, i) => i !== index));
  };

  const handleClearAll = () => {
    setSelectedFiles([]);
    setBatchResponse(null);
    setError(null);
  };

  const handleProcessBatch = async () => {
    if (selectedFiles.length === 0) return;

    setIsLoading(true);
    setError(null);

    try {
      const data = await api.analyzeBatch(selectedFiles, generateHeatmaps);
      setBatchResponse(data);
    } catch (err: any) {
      setError(err.message || 'Batch analysis failed. Please ensure the backend server is reachable.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="text-center max-w-2xl mx-auto pt-4">
        <h1 className="text-3xl sm:text-4xl font-black tracking-tight text-slate-900 dark:text-white">
          Batch Image Analysis Studio
        </h1>
        <p className="mt-2 text-sm sm:text-base text-slate-600 dark:text-slate-400">
          Upload up to 20 images simultaneously for parallelized computer vision evaluation and automated quality filtering.
        </p>
      </div>

      {/* Batch Upload Area */}
      {!batchResponse && (
        <div className="max-w-3xl mx-auto space-y-5">
          <Dropzone
            onFileSelect={handleFilesSelect}
            multiple={true}
            maxFiles={20}
            disabled={isLoading}
          />

          {/* Options & Queue Bar */}
          {selectedFiles.length > 0 && (
            <div className="glass-card rounded-2xl p-5 border border-slate-200 dark:border-slate-800 space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-200 dark:border-slate-800">
                <div>
                  <h3 className="font-bold text-sm text-slate-900 dark:text-white">
                    Queued Images ({selectedFiles.length} / 20)
                  </h3>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Total payload size: {(selectedFiles.reduce((acc, f) => acc + f.size, 0) / (1024 * 1024)).toFixed(2)} MB
                  </p>
                </div>

                <div className="flex items-center gap-3">
                  <label className="flex items-center gap-2 text-xs font-medium text-slate-700 dark:text-slate-300 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={generateHeatmaps}
                      onChange={e => setGenerateHeatmaps(e.target.checked)}
                      className="rounded text-teal-600 focus:ring-teal-500"
                    />
                    <span>Generate Spatial Heatmaps</span>
                  </label>

                  <button
                    onClick={handleClearAll}
                    disabled={isLoading}
                    className="text-xs font-semibold text-rose-500 hover:text-rose-600 p-1"
                  >
                    Clear All
                  </button>
                </div>
              </div>

              {/* Selected Files Chip Grid */}
              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2.5 max-h-56 overflow-y-auto pr-1">
                {selectedFiles.map((file, idx) => (
                  <div
                    key={idx}
                    className="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 flex items-center justify-between text-xs"
                  >
                    <div className="truncate mr-2">
                      <div className="font-semibold text-slate-900 dark:text-white truncate">
                        {file.name}
                      </div>
                      <div className="text-[10px] text-slate-400">
                        {(file.size / 1024).toFixed(1)} KB
                      </div>
                    </div>
                    <button
                      onClick={() => handleRemoveFile(idx)}
                      disabled={isLoading}
                      className="text-slate-400 hover:text-rose-500 shrink-0 p-1"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                ))}
              </div>

              {/* Submit Button */}
              <div className="pt-2 flex justify-end">
                <button
                  onClick={handleProcessBatch}
                  disabled={isLoading || selectedFiles.length === 0}
                  className="flex items-center gap-2 px-6 py-2.5 rounded-xl bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-500 hover:to-emerald-500 text-white text-sm font-bold shadow-lg shadow-teal-500/25 hover:shadow-teal-500/40 transition-all disabled:opacity-50"
                >
                  {isLoading ? (
                    <>
                      <RefreshCw className="w-4 h-4 animate-spin" />
                      <span>Processing {selectedFiles.length} Images...</span>
                    </>
                  ) : (
                    <>
                      <Sparkles className="w-4 h-4" />
                      <span>Analyze All {selectedFiles.length} Images</span>
                    </>
                  )}
                </button>
              </div>
            </div>
          )}

          {error && (
            <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-700 dark:text-rose-400 flex items-start gap-3 text-xs sm:text-sm">
              <AlertTriangle className="w-5 h-5 text-rose-500 shrink-0 mt-0.5" />
              <div>
                <div className="font-bold">Batch Error</div>
                <div className="mt-0.5">{error}</div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Batch Results View */}
      {batchResponse && (
        <div className="space-y-6">
          {/* Top Bar */}
          <div className="flex items-center justify-between glass-card p-4 rounded-2xl border border-slate-200 dark:border-slate-800">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-teal-500/10 text-teal-500 flex items-center justify-center">
                <Layers className="w-5 h-5" />
              </div>
              <div>
                <div className="font-bold text-sm text-slate-900 dark:text-white">
                  Batch Execution Completed
                </div>
                <div className="text-xs text-slate-500 dark:text-slate-400 flex items-center gap-2 mt-0.5">
                  <span className="flex items-center gap-1 text-teal-600 dark:text-teal-400 font-medium">
                    <Clock className="w-3 h-3" />
                    {batchResponse.summary.total_processing_time_ms.toFixed(1)}ms total batch time
                  </span>
                </div>
              </div>
            </div>

            <button
              onClick={handleClearAll}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-xs font-semibold text-slate-700 dark:text-slate-200 transition-all border border-slate-200 dark:border-slate-700"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Start New Batch</span>
            </button>
          </div>

          {/* Aggregated Metrics Summary Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
            <div className="p-4 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm text-center">
              <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">Total Files</span>
              <span className="text-2xl font-black text-slate-900 dark:text-white mt-1 block">
                {batchResponse.summary.total_files}
              </span>
            </div>

            <div className="p-4 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm text-center">
              <span className="text-[11px] font-bold text-emerald-500 uppercase tracking-wider block">Acceptable</span>
              <span className="text-2xl font-black text-emerald-600 dark:text-emerald-400 mt-1 block">
                {batchResponse.summary.acceptable_count}
              </span>
            </div>

            <div className="p-4 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm text-center">
              <span className="text-[11px] font-bold text-amber-500 uppercase tracking-wider block">Degraded</span>
              <span className="text-2xl font-black text-amber-600 dark:text-amber-400 mt-1 block">
                {batchResponse.summary.degraded_count}
              </span>
            </div>

            <div className="p-4 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm text-center">
              <span className="text-[11px] font-bold text-rose-500 uppercase tracking-wider block">Defective</span>
              <span className="text-2xl font-black text-rose-600 dark:text-rose-400 mt-1 block">
                {batchResponse.summary.defective_count}
              </span>
            </div>

            <div className="p-4 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm text-center">
              <span className="text-[11px] font-bold text-teal-500 uppercase tracking-wider block">Avg Score</span>
              <span className="text-2xl font-black text-teal-600 dark:text-teal-400 mt-1 block">
                {batchResponse.summary.average_quality_score.toFixed(1)}
              </span>
            </div>

            <div className="p-4 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm text-center">
              <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">Failed Files</span>
              <span className={`text-2xl font-black mt-1 block ${batchResponse.summary.failed_analyses > 0 ? 'text-rose-500' : 'text-slate-900 dark:text-white'}`}>
                {batchResponse.summary.failed_analyses}
              </span>
            </div>
          </div>

          {/* Individual Batch Items Table */}
          <div className="glass-card rounded-2xl border border-slate-200 dark:border-slate-800 overflow-hidden">
            <div className="p-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
              <h3 className="font-bold text-sm text-slate-900 dark:text-white">
                Individual Evaluation Breakdown
              </h3>
              <span className="text-xs text-slate-500 dark:text-slate-400">
                Click any row to view explainability & heatmaps
              </span>
            </div>

            <div className="divide-y divide-slate-200 dark:divide-slate-800">
              {batchResponse.items.map((item, idx) => {
                const isExpanded = expandedItem === idx;
                const isSuccess = item.status === 'success' && item.result;

                return (
                  <div key={idx} className="transition-colors hover:bg-slate-50/50 dark:hover:bg-slate-800/30">
                    <div
                      onClick={() => isSuccess && setExpandedItem(isExpanded ? null : idx)}
                      className={`p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 cursor-pointer ${
                        isExpanded ? 'bg-teal-500/5' : ''
                      }`}
                    >
                      <div className="flex items-center gap-3 overflow-hidden">
                        <span className="w-6 text-xs font-mono text-slate-400">#{idx + 1}</span>
                        <div className="overflow-hidden">
                          <div className="font-semibold text-sm text-slate-900 dark:text-white truncate">
                            {item.original_filename}
                          </div>
                          <div className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                            {isSuccess ? `${item.result?.processing_time_ms.toFixed(1)}ms` : `Status Code: ${item.status_code || 400}`}
                          </div>
                        </div>
                      </div>

                      {/* Right Result Badges */}
                      <div className="flex items-center gap-3 shrink-0">
                        {isSuccess ? (
                          <>
                            <div className="text-right">
                              <span className="font-black text-sm text-slate-900 dark:text-white">
                                {item.result?.quality_score.toFixed(1)}
                              </span>
                              <span className="text-[10px] text-slate-400 block">/ 100</span>
                            </div>

                            <span
                              className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider border ${
                                item.result?.quality_label === 'ACCEPTABLE'
                                  ? 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/30'
                                  : item.result?.quality_label === 'DEGRADED'
                                  ? 'bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/30'
                                  : 'bg-rose-500/10 text-rose-600 dark:text-rose-400 border-rose-500/30'
                              }`}
                            >
                              {item.result?.quality_label}
                            </span>
                          </>
                        ) : (
                          <div className="flex items-center gap-2">
                            <span className="px-3 py-1 rounded-full text-xs font-bold bg-rose-500/10 text-rose-600 dark:text-rose-400 border border-rose-500/30">
                              FAILED: {item.error || 'Validation error'}
                            </span>
                          </div>
                        )}
                      </div>
                    </div>

                    {/* Expanded Detail Panel */}
                    {isExpanded && item.result && (
                      <div className="p-5 bg-slate-50 dark:bg-slate-800/40 border-t border-slate-200 dark:border-slate-700/60 space-y-4 animate-fade-in">
                        <p className="text-xs text-slate-700 dark:text-slate-300 font-medium bg-white dark:bg-slate-900 p-3.5 rounded-xl border border-slate-200 dark:border-slate-800">
                          {item.result.explanation.summary}
                        </p>

                        {item.result.heatmap && (
                          <div className="flex items-center gap-4">
                            <div className="w-36 h-28 bg-slate-950 rounded-xl overflow-hidden shrink-0 border border-slate-700">
                              <img
                                src={api.getMediaUrl(item.result.heatmap.heatmap_url)}
                                alt="Heatmap"
                                className="w-full h-full object-contain"
                              />
                            </div>
                            <div className="text-xs space-y-1">
                              <span className="font-bold text-slate-900 dark:text-white block">Spatial Localization</span>
                              <span className="text-slate-500 dark:text-slate-400 block">
                                Grid: {item.result.heatmap.grid_size} • Min Score: {item.result.heatmap.min_local_score}
                              </span>
                              <span className="text-slate-500 dark:text-slate-400 block">
                                Issues: {item.result.issues.map(iss => `${iss.type} (${iss.severity})`).join(', ') || 'None'}
                              </span>
                            </div>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
