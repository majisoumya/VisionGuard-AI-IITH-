import React, { useEffect, useState } from 'react';
import { History, Search, Trash2, RefreshCw, X } from 'lucide-react';
import { AnalysisSummaryItem, AnalysisResult } from '../types';
import { api } from '../services/api';
import { QualityGauge } from '../components/QualityGauge';
import { HeatmapViewer } from '../components/HeatmapViewer';
import { StatisticsGrid } from '../components/StatisticsGrid';
import { ExplainabilityCard } from '../components/ExplainabilityCard';

export const HistoryPage: React.FC = () => {
  const [analyses, setAnalyses] = useState<AnalysisSummaryItem[]>([]);
  const [page, setPage] = useState<number>(1);
  const [filterLabel, setFilterLabel] = useState<string>('ALL');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [selectedAnalysis, setSelectedAnalysis] = useState<AnalysisResult | null>(null);

  const fetchHistory = async () => {
    setIsLoading(true);
    try {
      const data = await api.getAnalyses(page, 20, filterLabel);
      setAnalyses(data.items);
    } catch (err) {
      console.error('Failed to load history:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, [page, filterLabel]);

  const handleDelete = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!window.confirm('Are you sure you want to delete this analysis record?')) return;

    try {
      await api.deleteAnalysis(id);
      setAnalyses(prev => prev.filter(item => item.id !== id));
    } catch (err) {
      console.error('Failed to delete analysis:', err);
    }
  };

  const handleOpenDetail = async (id: string) => {
    try {
      const detail = await api.getAnalysisById(id);
      setSelectedAnalysis(detail);
    } catch (err) {
      console.error('Failed to load detail:', err);
    }
  };

  const filteredAnalyses = analyses.filter(item =>
    item.original_filename.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="text-center max-w-2xl mx-auto pt-4">
        <h1 className="text-3xl sm:text-4xl font-black tracking-tight text-slate-900 dark:text-white">
          Analysis Records & History
        </h1>
        <p className="mt-2 text-sm sm:text-base text-slate-600 dark:text-slate-400">
          Search, filter, and inspect previously evaluated images persisted in your local/Supabase database.
        </p>
      </div>

      {/* Control Bar: Search & Filter Tabs */}
      <div className="glass-card rounded-2xl p-4 border border-slate-200 dark:border-slate-800 flex flex-col md:flex-row items-center justify-between gap-4">
        {/* Search input */}
        <div className="relative w-full md:w-80">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            placeholder="Search by filename..."
            value={searchQuery}
            onChange={e => setSearchQuery(e.target.value)}
            className="w-full pl-9 pr-4 py-2 text-xs sm:text-sm rounded-xl bg-slate-100 dark:bg-slate-800/80 border border-slate-200 dark:border-slate-700 text-slate-900 dark:text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-teal-500"
          />
        </div>

        {/* Filter Pills */}
        <div className="flex items-center gap-1.5 p-1 rounded-xl bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-xs font-semibold overflow-x-auto w-full md:w-auto">
          {['ALL', 'ACCEPTABLE', 'DEGRADED', 'DEFECTIVE'].map(label => (
            <button
              key={label}
              onClick={() => {
                setFilterLabel(label);
                setPage(1);
              }}
              className={`px-3 py-1.5 rounded-lg transition-all capitalize ${
                filterLabel === label
                  ? 'bg-white dark:bg-teal-500/20 text-teal-700 dark:text-teal-300 shadow-sm border border-slate-200/50 dark:border-teal-500/30'
                  : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
              }`}
            >
              {label.toLowerCase()}
            </button>
          ))}

          <button
            onClick={fetchHistory}
            disabled={isLoading}
            className="p-1.5 text-slate-400 hover:text-slate-700 dark:hover:text-white transition-colors"
            title="Refresh"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {/* History Grid */}
      {isLoading && analyses.length === 0 ? (
        <div className="p-12 text-center">
          <RefreshCw className="w-8 h-8 text-teal-500 animate-spin mx-auto mb-3" />
          <span className="text-sm font-semibold text-slate-500">Loading analysis history...</span>
        </div>
      ) : filteredAnalyses.length === 0 ? (
        <div className="p-12 glass-card rounded-2xl text-center border border-slate-200 dark:border-slate-800">
          <History className="w-10 h-10 text-slate-400 mx-auto mb-3" />
          <h3 className="text-base font-bold text-slate-900 dark:text-white">No Analysis Records Found</h3>
          <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto">
            {searchQuery
              ? `No records matching "${searchQuery}".`
              : 'Upload and analyze images in the Analyze tab to build your quality database.'}
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {filteredAnalyses.map(item => {
            const isAcceptable = item.quality_label === 'ACCEPTABLE';
            const isDefective = item.quality_label === 'DEFECTIVE';
            const dateStr = new Date(item.created_at).toLocaleString();

            return (
              <div
                key={item.id}
                onClick={() => handleOpenDetail(item.id)}
                className="glass-card rounded-2xl p-4 border border-slate-200 dark:border-slate-800 hover:border-teal-500/50 hover:shadow-lg transition-all cursor-pointer group flex flex-col justify-between"
              >
                <div>
                  {/* Top Thumbnail & Status */}
                  <div className="flex items-center gap-3 mb-3">
                    <div className="w-16 h-16 rounded-xl bg-slate-950 overflow-hidden shrink-0 border border-slate-200 dark:border-slate-700 flex items-center justify-center">
                      <img
                        src={api.getMediaUrl(`/api/v1/analyses/media/${item.stored_filename}`)}
                        alt={item.original_filename}
                        className="w-full h-full object-cover group-hover:scale-105 transition-transform"
                        onError={(e: any) => {
                          e.target.style.display = 'none';
                        }}
                      />
                    </div>

                    <div className="overflow-hidden flex-1">
                      <div className="font-bold text-sm text-slate-900 dark:text-white truncate">
                        {item.original_filename}
                      </div>
                      <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">
                        {item.image_width}x{item.image_height} • {(item.file_size / 1024).toFixed(1)} KB
                      </div>
                    </div>
                  </div>

                  {/* Score & Label Badges */}
                  <div className="flex items-center justify-between py-2 border-t border-slate-100 dark:border-slate-800/80 text-xs">
                    <span className="text-slate-500">Quality Score:</span>
                    <span className="font-black font-mono text-sm text-slate-900 dark:text-white">
                      {item.quality_score.toFixed(1)} / 100
                    </span>
                  </div>

                  <div className="flex items-center justify-between py-1 text-xs">
                    <span className="text-slate-500">Status:</span>
                    <span
                      className={`px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider border ${
                        isAcceptable
                          ? 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/30'
                          : isDefective
                          ? 'bg-rose-500/10 text-rose-600 dark:text-rose-400 border-rose-500/30'
                          : 'bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/30'
                      }`}
                    >
                      {item.quality_label}
                    </span>
                  </div>
                </div>

                {/* Footer: Date & Delete */}
                <div className="mt-3 pt-3 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between text-[11px] text-slate-400">
                  <span>{dateStr}</span>
                  <div className="flex items-center gap-1">
                    <button
                      onClick={e => handleDelete(item.id, e)}
                      className="p-1 text-slate-400 hover:text-rose-500 transition-colors"
                      title="Delete Record"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Detail Modal */}
      {selectedAnalysis && (
        <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
          <div className="glass-card w-full max-w-4xl rounded-2xl border border-slate-200 dark:border-slate-800 p-6 space-y-6 max-h-[90vh] overflow-y-auto animate-scale-in">
            {/* Modal Header */}
            <div className="flex items-center justify-between pb-4 border-b border-slate-200 dark:border-slate-800 sticky top-0 bg-white/95 dark:bg-slate-900/95 z-10">
              <div>
                <h3 className="text-lg font-bold text-slate-900 dark:text-white">
                  {selectedAnalysis.original_filename}
                </h3>
                <span className="text-xs text-slate-500">
                  Model: {selectedAnalysis.model_version} • Latency: {selectedAnalysis.processing_time_ms}ms
                </span>
              </div>

              <button
                onClick={() => setSelectedAnalysis(null)}
                className="p-2 rounded-xl text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800 transition-all"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Score & Gauge */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
              <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/40 border border-slate-200 dark:border-slate-700/60">
                <QualityGauge
                  score={selectedAnalysis.quality_score}
                  label={selectedAnalysis.quality_label}
                  confidence={selectedAnalysis.overall_confidence}
                  size={160}
                />
              </div>

              <div className="md:col-span-2 space-y-3">
                <h4 className="font-bold text-sm text-slate-900 dark:text-white">
                  Detected Defect Issues ({selectedAnalysis.issues.length})
                </h4>
                {selectedAnalysis.issues.length === 0 ? (
                  <div className="p-4 rounded-xl bg-emerald-500/10 text-xs font-semibold text-emerald-700 dark:text-emerald-300">
                    No major defects recorded for this image.
                  </div>
                ) : (
                  <div className="space-y-2">
                    {selectedAnalysis.issues.map((iss, i) => (
                      <div
                        key={i}
                        className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800/40 border border-slate-200 dark:border-slate-700 text-xs flex items-center justify-between"
                      >
                        <span className="font-bold capitalize text-slate-900 dark:text-white">
                          {iss.type}
                        </span>
                        <span className="text-rose-500 font-semibold uppercase text-[10px]">
                          {iss.severity} severity ({(iss.confidence * 100).toFixed(0)}%)
                        </span>
                      </div>
                    ))}
                  </div>
                )}

                {selectedAnalysis.explanation && (
                  <div className="p-3.5 rounded-xl bg-teal-500/10 border border-teal-500/20 text-xs text-slate-800 dark:text-slate-200">
                    {selectedAnalysis.explanation.summary}
                  </div>
                )}
              </div>
            </div>

            {/* Heatmap Viewer */}
            <HeatmapViewer
              originalUrl={`/api/v1/analyses/media/${selectedAnalysis.stored_filename}`}
              heatmap={selectedAnalysis.heatmap}
            />

            {/* Visual Intelligence & Explainable AI */}
            <ExplainabilityCard
              explanation={selectedAnalysis.explanation}
              statistics={selectedAnalysis.statistics}
            />

            {/* Statistics */}
            <StatisticsGrid statistics={selectedAnalysis.statistics} />
          </div>
        </div>
      )}
    </div>
  );
};
