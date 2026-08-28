import React, { useEffect, useState } from 'react';
import {
  History,
  Search,
  Trash2,
  RefreshCw,
  Clock,
  Database,
  ChevronRight,
} from 'lucide-react';
import { AnalysisSummaryItem } from '../types';
import { api } from '../services/api';

interface HistoryPageProps {
  onSelectReport?: (id: string) => void;
}

export const HistoryPage: React.FC<HistoryPageProps> = ({ onSelectReport }) => {
  const [analyses, setAnalyses] = useState<AnalysisSummaryItem[]>([]);
  const [page, setPage] = useState<number>(1);
  const [filterLabel, setFilterLabel] = useState<string>('ALL');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(false);

  const fetchHistory = async () => {
    setIsLoading(true);
    try {
      const data = await api.getAnalyses(page, 50, filterLabel);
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
    if (!window.confirm('Are you sure you want to delete this analysis record from Supabase Cloud?')) return;

    try {
      await api.deleteAnalysis(id);
      setAnalyses(prev => prev.filter(item => item.id !== id));
    } catch (err) {
      console.error('Failed to delete analysis:', err);
    }
  };

  const handleCardClick = (id: string) => {
    if (onSelectReport) {
      onSelectReport(id);
    }
  };

  const filteredAnalyses = analyses.filter(item =>
    item.original_filename.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="space-y-8 animate-fade-in pb-16">
      {/* Header Banner */}
      <div className="text-center max-w-2xl mx-auto pt-4">
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-teal-500/10 text-teal-600 dark:text-teal-400 text-xs font-bold mb-3 border border-teal-500/20 shadow-sm">
          <Database className="w-3.5 h-3.5" />
          <span>Supabase Cloud PostgreSQL Database</span>
        </div>
        <h1 className="text-3xl sm:text-4xl font-black tracking-tight text-slate-900 dark:text-white">
          Analysis Records & History
        </h1>
        <p className="mt-2 text-sm sm:text-base text-slate-600 dark:text-slate-400">
          Search, filter, and inspect previously evaluated images. Click any card to open its dedicated full analysis report.
        </p>
      </div>

      {/* Control Bar: Search & Filter Tabs */}
      <div className="glass-card rounded-2xl p-4 border border-slate-200 dark:border-slate-800 flex flex-col md:flex-row items-center justify-between gap-4 shadow-md">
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
              className={`px-3.5 py-1.5 rounded-lg transition-all capitalize ${
                filterLabel === label
                  ? 'bg-white dark:bg-teal-500/20 text-teal-700 dark:text-teal-300 shadow-sm border border-slate-200/50 dark:border-teal-500/30 font-bold'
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
            title="Refresh from Supabase"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {/* History Grid */}
      {isLoading && analyses.length === 0 ? (
        <div className="p-20 text-center">
          <RefreshCw className="w-10 h-10 text-teal-500 animate-spin mx-auto mb-3" />
          <span className="text-sm font-semibold text-slate-500">Querying Supabase Cloud database...</span>
        </div>
      ) : filteredAnalyses.length === 0 ? (
        <div className="p-16 glass-card rounded-3xl text-center border border-slate-200 dark:border-slate-800 shadow-sm">
          <History className="w-12 h-12 text-slate-400 mx-auto mb-3" />
          <h3 className="text-base font-bold text-slate-900 dark:text-white">No Analysis Records Found</h3>
          <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto">
            {searchQuery
              ? `No records matching "${searchQuery}".`
              : 'Upload and analyze images in the Analyze tab to build your quality database.'}
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredAnalyses.map(item => {
            const isAcceptable = item.quality_label === 'ACCEPTABLE';
            const isDefective = item.quality_label === 'DEFECTIVE';
            const dateStr = new Date(item.created_at).toLocaleString();

            return (
              <div
                key={item.id}
                onClick={() => handleCardClick(item.id)}
                className="glass-card rounded-3xl p-5 border border-slate-200 dark:border-slate-800 hover:border-teal-500/60 hover:shadow-xl hover:shadow-teal-500/10 hover:-translate-y-1 transition-all duration-300 cursor-pointer group flex flex-col justify-between"
              >
                <div>
                  {/* Top Thumbnail & Status */}
                  <div className="flex items-center gap-3.5 mb-3.5">
                    <div className="w-16 h-16 rounded-2xl bg-slate-950 overflow-hidden shrink-0 border border-slate-200 dark:border-slate-700 flex items-center justify-center relative shadow-inner">
                      <img
                        src={api.getMediaUrl(`/api/v1/analyses/media/${item.stored_filename}`)}
                        alt={item.original_filename}
                        className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500"
                        onError={(e: any) => {
                          e.target.style.display = 'none';
                        }}
                      />
                    </div>

                    <div className="overflow-hidden flex-1">
                      <div className="font-bold text-sm text-slate-900 dark:text-white truncate group-hover:text-teal-600 dark:group-hover:text-teal-400 transition-colors">
                        {item.original_filename}
                      </div>
                      <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5 font-mono">
                        {item.image_width}x{item.image_height} • {(item.file_size / 1024).toFixed(1)} KB
                      </div>
                    </div>
                  </div>

                  {/* Score & Label Badges */}
                  <div className="flex items-center justify-between py-2.5 border-t border-slate-100 dark:border-slate-800/80 text-xs">
                    <span className="text-slate-500 font-medium">Quality Score:</span>
                    <span className="font-black font-mono text-sm text-slate-900 dark:text-white">
                      {item.quality_score.toFixed(1)} / 100
                    </span>
                  </div>

                  <div className="flex items-center justify-between py-1.5 text-xs">
                    <span className="text-slate-500 font-medium">Status:</span>
                    <span
                      className={`px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider border ${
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

                {/* Footer: Date & Open Report */}
                <div className="mt-4 pt-3 border-t border-slate-100 dark:border-slate-800/80 flex items-center justify-between text-[11px] text-slate-400">
                  <span className="flex items-center gap-1">
                    <Clock className="w-3 h-3 text-slate-400" />
                    {dateStr}
                  </span>
                  <div className="flex items-center gap-2">
                    <span className="text-teal-600 dark:text-teal-400 font-bold group-hover:translate-x-1 transition-transform flex items-center gap-0.5">
                      View Report
                      <ChevronRight className="w-3.5 h-3.5" />
                    </span>
                    <button
                      onClick={e => handleDelete(item.id, e)}
                      className="p-1.5 rounded-lg text-slate-400 hover:text-rose-500 hover:bg-rose-500/10 transition-all ml-1"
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
    </div>
  );
};
