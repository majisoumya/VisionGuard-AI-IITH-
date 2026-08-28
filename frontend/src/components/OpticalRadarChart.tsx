import React from 'react';
import { Radar } from 'lucide-react';

interface OpticalRadarChartProps {
  statistics?: Record<string, number>;
  size?: number;
}

export const OpticalRadarChart: React.FC<OpticalRadarChartProps> = ({
  statistics,
  size = 320,
}) => {
  if (!statistics) return null;

  // Compute normalized scores (0 to 100) for 6 core optical axes
  // 1. Sharpness: based on laplacian_variance (target ~250+)
  const sharpnessRaw = statistics.laplacian_variance ?? 0;
  const sharpnessScore = Math.min(100, Math.max(5, (sharpnessRaw / 250) * 100));

  // 2. Noise Purity: lower noise_estimate is better (target < 1.2, max ~15)
  const noiseRaw = statistics.noise_estimate ?? 0;
  const noiseScore = Math.min(100, Math.max(5, Math.max(0, 1 - noiseRaw / 12) * 100));

  // 3. Exposure Balance: penalizes extreme shadow and highlight clipping
  const darkRatio = statistics.dark_pixel_ratio ?? 0;
  const brightRatio = statistics.bright_pixel_ratio ?? 0;
  const clippingPenalty = (darkRatio + brightRatio) * 100;
  const exposureScore = Math.min(100, Math.max(5, Math.max(0, 100 - clippingPenalty * 1.8)));

  // 4. Contrast: based on contrast_rms and michelson_contrast
  const contrastRms = statistics.contrast_rms ?? 0;
  const contrastScore = Math.min(100, Math.max(5, (contrastRms / 65) * 100));

  // 5. Colorfulness: based on colorfulness metric (target ~45+)
  const colorRaw = statistics.colorfulness ?? 0;
  const colorScore = Math.min(100, Math.max(5, (colorRaw / 50) * 100));

  // 6. Texture / Entropy: based on entropy (nominal ~7.0 / 8.0)
  const entropyRaw = statistics.entropy ?? 0;
  const textureScore = Math.min(100, Math.max(5, (entropyRaw / 7.5) * 100));

  const axes = [
    { label: 'Sharpness & Focus', value: sharpnessScore, raw: `${sharpnessRaw.toFixed(1)} var` },
    { label: 'Signal Purity (Low Noise)', value: noiseScore, raw: `${noiseRaw.toFixed(2)} σ` },
    { label: 'Exposure Balance', value: exposureScore, raw: `${(100 - exposureScore).toFixed(0)}% clip` },
    { label: 'Contrast Depth', value: contrastScore, raw: `${contrastRms.toFixed(1)} rms` },
    { label: 'Color Vividness', value: colorScore, raw: `${colorRaw.toFixed(1)} score` },
    { label: 'Texture / Detail', value: textureScore, raw: `${entropyRaw.toFixed(2)} bits` },
  ];

  const numAxes = axes.length;
  const center = size / 2;
  const radius = center - 52;

  // Helper to convert polar coordinates to Cartesian
  const getCoordinates = (index: number, valueRatio: number) => {
    const angle = (Math.PI * 2 / numAxes) * index - Math.PI / 2;
    const r = radius * valueRatio;
    return {
      x: center + r * Math.cos(angle),
      y: center + r * Math.sin(angle),
    };
  };

  // Concentric polygon levels (20%, 40%, 60%, 80%, 100%)
  const levels = [0.2, 0.4, 0.6, 0.8, 1.0];

  // User image polygon points
  const points = axes.map((axis, i) => {
    const coords = getCoordinates(i, axis.value / 100);
    return `${coords.x},${coords.y}`;
  }).join(' ');

  // Ideal target baseline polygon (all 100%)
  const idealPoints = axes.map((_, i) => {
    const coords = getCoordinates(i, 1.0);
    return `${coords.x},${coords.y}`;
  }).join(' ');

  return (
    <div className="flex flex-col items-center justify-center p-3">
      <div className="flex items-center justify-between w-full mb-2">
        <h4 className="text-xs font-bold text-slate-700 dark:text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
          <Radar className="w-4 h-4 text-teal-500" />
          Optical Quality Radar Chart
        </h4>
        <div className="flex items-center gap-3 text-[11px] font-medium">
          <span className="flex items-center gap-1 text-teal-600 dark:text-teal-400">
            <span className="w-2.5 h-2.5 rounded-sm bg-teal-500/80" />
            Uploaded Image
          </span>
          <span className="flex items-center gap-1 text-slate-400">
            <span className="w-2.5 h-2.5 border border-dashed border-slate-400 rounded-sm" />
            Ideal Baseline
          </span>
        </div>
      </div>

      <div className="relative flex items-center justify-center">
        <svg width={size} height={size} className="overflow-visible">
          {/* Concentric Grid Polygons */}
          {levels.map((level, lIdx) => {
            const levelPoints = axes.map((_, i) => {
              const coords = getCoordinates(i, level);
              return `${coords.x},${coords.y}`;
            }).join(' ');

            return (
              <polygon
                key={lIdx}
                points={levelPoints}
                className="stroke-slate-200 dark:stroke-slate-800 fill-none"
                strokeWidth={1}
              />
            );
          })}

          {/* Radial Axis Lines */}
          {axes.map((_, i) => {
            const endCoords = getCoordinates(i, 1.0);
            return (
              <line
                key={i}
                x1={center}
                y1={center}
                x2={endCoords.x}
                y2={endCoords.y}
                className="stroke-slate-200 dark:stroke-slate-800"
                strokeWidth={1}
              />
            );
          })}

          {/* Ideal Baseline Outline */}
          <polygon
            points={idealPoints}
            className="stroke-emerald-500/40 fill-none"
            strokeWidth={1.5}
            strokeDasharray="4 3"
          />

          {/* Uploaded Image Polygon Area */}
          <polygon
            points={points}
            className="fill-teal-500/25 stroke-teal-500 transition-all duration-700 ease-out glow-teal"
            strokeWidth={2.5}
          />

          {/* Vertex Points & Labels */}
          {axes.map((axis, i) => {
            const vertexCoords = getCoordinates(i, axis.value / 100);
            const labelCoords = getCoordinates(i, 1.22);

            let textAnchor: 'start' | 'end' | 'middle' = 'middle';
            if (labelCoords.x > center + 15) textAnchor = 'start';
            else if (labelCoords.x < center - 15) textAnchor = 'end';

            return (
              <g key={i}>
                {/* Vertex Circle */}
                <circle
                  cx={vertexCoords.x}
                  cy={vertexCoords.y}
                  r={4}
                  className="fill-teal-400 stroke-white dark:stroke-slate-900 shadow-md"
                  strokeWidth={2}
                />

                {/* Axis Label */}
                <text
                  x={labelCoords.x}
                  y={labelCoords.y}
                  textAnchor={textAnchor}
                  className="text-[10px] font-bold fill-slate-700 dark:fill-slate-300 select-none"
                >
                  {axis.label}
                </text>
                <text
                  x={labelCoords.x}
                  y={labelCoords.y + 11}
                  textAnchor={textAnchor}
                  className="text-[9px] font-mono font-medium fill-slate-400 select-none"
                >
                  {axis.raw} ({axis.value.toFixed(0)}%)
                </text>
              </g>
            );
          })}
        </svg>
      </div>
    </div>
  );
};
