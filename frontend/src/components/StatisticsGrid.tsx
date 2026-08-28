import React from 'react';
import { BarChart3, Sun, Activity, Eye, Zap, Palette, FileText } from 'lucide-react';

interface StatisticsGridProps {
  statistics?: Record<string, number>;
}

export const StatisticsGrid: React.FC<StatisticsGridProps> = ({ statistics }) => {
  if (!statistics) return null;

  const categories = [
    {
      name: 'Sharpness & Focus',
      icon: Eye,
      color: 'text-cyan-500',
      items: [
        { key: 'laplacian_variance', label: 'Laplacian Variance', unit: 'var', format: (v: number) => v.toFixed(1) },
        { key: 'tenengrad_gradient', label: 'Tenengrad Gradient', unit: 'energy', format: (v: number) => v.toFixed(0) },
      ],
    },
    {
      name: 'Exposure & Lighting',
      icon: Sun,
      color: 'text-amber-500',
      items: [
        { key: 'mean_brightness', label: 'Mean Brightness', unit: '0-255', format: (v: number) => v.toFixed(1) },
        { key: 'dark_pixel_ratio', label: 'Dark Pixel Ratio', unit: '%', format: (v: number) => `${(v * 100).toFixed(1)}%` },
        { key: 'bright_pixel_ratio', label: 'Bright Pixel Ratio', unit: '%', format: (v: number) => `${(v * 100).toFixed(1)}%` },
        { key: 'dynamic_range', label: 'Dynamic Range (P99-P1)', unit: 'span', format: (v: number) => v.toFixed(0) },
      ],
    },
    {
      name: 'Contrast & Modulation',
      icon: Zap,
      color: 'text-indigo-500',
      items: [
        { key: 'contrast_rms', label: 'RMS Contrast', unit: 'std', format: (v: number) => v.toFixed(1) },
        { key: 'michelson_contrast', label: 'Michelson Contrast', unit: 'ratio', format: (v: number) => v.toFixed(3) },
      ],
    },
    {
      name: 'Noise & Signal Quality',
      icon: Activity,
      color: 'text-rose-500',
      items: [
        { key: 'noise_estimate', label: 'Noise Estimate (Immerkaer)', unit: 'sigma', format: (v: number) => v.toFixed(3) },
      ],
    },
    {
      name: 'Color & Chrominance',
      icon: Palette,
      color: 'text-emerald-500',
      items: [
        { key: 'colorfulness', label: 'Colorfulness (Hasler)', unit: 'metric', format: (v: number) => v.toFixed(1) },
        { key: 'mean_saturation', label: 'Mean Saturation', unit: 'ratio', format: (v: number) => v.toFixed(3) },
        { key: 'saturation_std', label: 'Saturation Variance', unit: 'std', format: (v: number) => v.toFixed(3) },
      ],
    },
    {
      name: 'Texture & Information',
      icon: FileText,
      color: 'text-purple-500',
      items: [
        { key: 'entropy', label: 'Shannon Entropy', unit: 'bits', format: (v: number) => v.toFixed(2) },
        { key: 'edge_density', label: 'Canny Edge Density', unit: 'density', format: (v: number) => v.toFixed(4) },
      ],
    },
  ];

  return (
    <div className="glass-card rounded-2xl p-5 border border-slate-200 dark:border-slate-800">
      {/* Header */}
      <div className="flex items-center gap-2.5 pb-4 border-b border-slate-200 dark:border-slate-800 mb-4">
        <div className="w-8 h-8 rounded-lg bg-teal-500/10 text-teal-500 flex items-center justify-center">
          <BarChart3 className="w-5 h-5" />
        </div>
        <div>
          <h3 className="font-bold text-base text-slate-900 dark:text-white">
            15-D Computer Vision Statistics
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            OpenCV & NumPy extracted physical image quality metrics
          </p>
        </div>
      </div>

      {/* Grid of Categories */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {categories.map((cat, idx) => {
          const Icon = cat.icon;
          return (
            <div
              key={idx}
              className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-800/40 border border-slate-200/80 dark:border-slate-700/60"
            >
              <div className="flex items-center gap-2 mb-2.5">
                <Icon className={`w-4 h-4 ${cat.color}`} />
                <h4 className="text-xs font-bold text-slate-700 dark:text-slate-300 uppercase tracking-wider">
                  {cat.name}
                </h4>
              </div>

              <div className="space-y-2">
                {cat.items.map((item, itemIdx) => {
                  const rawVal = statistics[item.key] ?? 0;
                  const formatted = item.format(rawVal);

                  return (
                    <div key={itemIdx} className="flex items-center justify-between text-xs">
                      <span className="text-slate-600 dark:text-slate-400">
                        {item.label}
                      </span>
                      <div className="flex items-center gap-1 font-mono">
                        <span className="font-semibold text-slate-900 dark:text-white">
                          {formatted}
                        </span>
                        <span className="text-[10px] text-slate-400">
                          {item.unit}
                        </span>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
