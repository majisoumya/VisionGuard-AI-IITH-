import React, { useState } from 'react';
import { Layers, Sparkles, AlertCircle, MapPin } from 'lucide-react';
import { HeatmapMetadata } from '../types';
import { api } from '../services/api';

interface HeatmapViewerProps {
  originalUrl?: string;
  heatmap?: HeatmapMetadata;
  title?: string;
}

export const HeatmapViewer: React.FC<HeatmapViewerProps> = ({
  originalUrl,
  heatmap,
  title = 'Spatial Quality Heatmap & Problem Localization',
}) => {
  const [viewMode, setViewMode] = useState<'overlay' | 'original' | 'split'>('overlay');

  const fullOriginalUrl = api.getMediaUrl(originalUrl);
  const fullHeatmapUrl = api.getMediaUrl(heatmap?.heatmap_url);

  return (
    <div className="glass-card rounded-2xl p-5 border border-slate-200 dark:border-slate-800">
      {/* Header & Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-200 dark:border-slate-800">
        <div>
          <h3 className="font-bold text-base text-slate-900 dark:text-white flex items-center gap-2">
            <Layers className="w-5 h-5 text-teal-500" />
            <span>{title}</span>
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Patch-based degradation localization (Red = Low Quality, Blue/Green = Nominal)
          </p>
        </div>

        {/* View Mode Toggle Buttons */}
        <div className="flex items-center p-1 rounded-xl bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-xs font-medium">
          <button
            onClick={() => setViewMode('overlay')}
            className={`px-3 py-1.5 rounded-lg transition-all ${
              viewMode === 'overlay'
                ? 'bg-white dark:bg-teal-500/20 text-teal-700 dark:text-teal-300 shadow-sm border border-slate-200/50 dark:border-teal-500/30 font-semibold'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            Heatmap Overlay
          </button>
          <button
            onClick={() => setViewMode('original')}
            className={`px-3 py-1.5 rounded-lg transition-all ${
              viewMode === 'original'
                ? 'bg-white dark:bg-teal-500/20 text-teal-700 dark:text-teal-300 shadow-sm border border-slate-200/50 dark:border-teal-500/30 font-semibold'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            Original Only
          </button>
          <button
            onClick={() => setViewMode('split')}
            className={`px-3 py-1.5 rounded-lg transition-all ${
              viewMode === 'split'
                ? 'bg-white dark:bg-teal-500/20 text-teal-700 dark:text-teal-300 shadow-sm border border-slate-200/50 dark:border-teal-500/30 font-semibold'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            Side by Side
          </button>
        </div>
      </div>

      {/* Visual Canvas Area */}
      <div className="mt-4">
        {viewMode === 'split' ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="flex flex-col items-center">
              <span className="text-xs font-semibold text-slate-500 mb-1.5 uppercase tracking-wider">
                Original Input
              </span>
              <div className="w-full h-64 sm:h-80 bg-slate-950 rounded-xl overflow-hidden flex items-center justify-center border border-slate-200 dark:border-slate-800">
                <img
                  src={fullOriginalUrl}
                  alt="Original input"
                  className="max-h-full max-w-full object-contain"
                />
              </div>
            </div>
            <div className="flex flex-col items-center">
              <span className="text-xs font-semibold text-teal-500 mb-1.5 uppercase tracking-wider flex items-center gap-1">
                <Sparkles className="w-3.5 h-3.5" />
                Degradation Heatmap
              </span>
              <div className="w-full h-64 sm:h-80 bg-slate-950 rounded-xl overflow-hidden flex items-center justify-center border border-slate-200 dark:border-slate-800">
                <img
                  src={fullHeatmapUrl || fullOriginalUrl}
                  alt="Heatmap overlay"
                  className="max-h-full max-w-full object-contain"
                />
              </div>
            </div>
          </div>
        ) : (
          <div className="w-full h-72 sm:h-96 bg-slate-950 rounded-xl overflow-hidden flex items-center justify-center border border-slate-200 dark:border-slate-800">
            <img
              src={viewMode === 'overlay' && fullHeatmapUrl ? fullHeatmapUrl : fullOriginalUrl}
              alt="Quality Analysis View"
              className="max-h-full max-w-full object-contain transition-all duration-300"
            />
          </div>
        )}
      </div>

      {/* Localized Defect Regions & Spatial Statistics */}
      {heatmap && heatmap.worst_regions && heatmap.worst_regions.length > 0 && (
        <div className="mt-5 pt-4 border-t border-slate-200 dark:border-slate-800">
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs font-bold text-slate-700 dark:text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
              <AlertCircle className="w-4 h-4 text-amber-500" />
              Top {heatmap.worst_regions.length} Lowest Quality Patches Located Across Image
            </span>
            <span className="text-xs text-slate-500 dark:text-slate-400">
              Grid: {heatmap.grid_size} (25 Patches) | Min Local: {heatmap.min_local_score} | Avg: {heatmap.average_local_score}
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
            {heatmap.worst_regions.map((region) => (
              <div
                key={region.region_id}
                className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700/60 flex items-center justify-between text-xs"
              >
                <div>
                  <div className="font-semibold text-slate-900 dark:text-white flex items-center gap-1.5">
                    <span className="px-1.5 py-0.5 rounded bg-rose-500/20 text-rose-500 text-[10px] font-extrabold flex items-center justify-center">
                      Patch #{region.region_id}
                    </span>
                    <span className="capitalize font-bold text-slate-800 dark:text-slate-200">
                      {region.primary_defect} Defect
                    </span>
                  </div>
                  <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-1 flex items-center gap-1">
                    <MapPin className="w-3 h-3 text-teal-500" />
                    <span>Offset: ({region.box_x}px, {region.box_y}px)</span>
                  </div>
                </div>

                <div className="text-right">
                  <span className="font-black text-rose-600 dark:text-rose-400 font-mono">
                    {region.quality_score.toFixed(1)} / 100
                  </span>
                  <div className="text-[10px] uppercase font-bold text-slate-400">
                    {region.severity} severity
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
