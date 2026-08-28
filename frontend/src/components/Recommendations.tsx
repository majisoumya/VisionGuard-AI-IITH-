import React from 'react';
import { Lightbulb, CheckCircle2, AlertTriangle, ArrowRight } from 'lucide-react';
import { IssueDetail } from '../types';

interface RecommendationsProps {
  issues?: IssueDetail[];
  qualityScore?: number;
  qualityLabel?: string;
}

export const Recommendations: React.FC<RecommendationsProps> = ({
  issues = [],
  qualityLabel = 'ACCEPTABLE',
}) => {
  const getFixSuggestions = (issueType?: string): { title: string; steps: string[] } => {
    const normalizedType = (issueType || '').toLowerCase();
    switch (normalizedType) {
      case 'blur':
        return {
          title: 'Optical Sharpness & Motion Correction',
          steps: [
            'Increase camera shutter speed (≥ 1/250s) to prevent motion blur.',
            'Calibrate autofocus point and avoid shooting below minimum focal distance.',
            'Apply unsharp masking or Wiener deconvolution filter during post-processing.',
          ],
        };
      case 'underexposure':
        return {
          title: 'Illumination & Dynamic Range Recovery',
          steps: [
            'Increase scene exposure compensation (+1.0 EV to +2.0 EV) or aperture.',
            'Add diffused fill lighting or reflectors to lift dark shadow clipping.',
            'Apply adaptive histogram equalization (CLAHE) to restore shadow details.',
          ],
        };
      case 'overexposure':
        return {
          title: 'Highlight Control & Gamma Correction',
          steps: [
            'Lower exposure compensation (-1.0 EV) or use a neutral density (ND) filter.',
            'Reduce harsh direct flash and meter for brightest highlight regions.',
            'Apply gamma correction curve (γ > 1.0) to recover midtone tonal separation.',
          ],
        };
      case 'noise':
        return {
          title: 'Sensor Gain & Noise Reduction',
          steps: [
            'Reduce camera ISO sensitivity (set to native base ISO 100 - 400).',
            'Increase ambient lighting to elevate Signal-to-Noise Ratio (SNR).',
            'Apply Non-Local Means (NLM) or Bilateral spatial de-noising filters.',
          ],
        };
      case 'severe_degradation':
        return {
          title: 'Source Re-acquisition & Lossless Compression',
          steps: [
            'Re-acquire original image at native uncompressed resolution (PNG/RAW).',
            'Avoid repeated lossy re-encoding or aggressive downsampling.',
            'Ensure transmission channel does not apply heavy compression downscaling.',
          ],
        };
      default:
        return {
          title: 'Visual Quality Optimization',
          steps: [
            'Inspect spatial lighting and sensor calibration for consistent results.',
          ],
        };
    }
  };

  const safeIssues = Array.isArray(issues) ? issues : [];
  const isPristine = safeIssues.length === 0 || qualityLabel.toUpperCase() === 'ACCEPTABLE';

  return (
    <div className="glass-card rounded-2xl p-5 border border-slate-200 dark:border-slate-800">
      <div className="flex items-center gap-2.5 pb-4 border-b border-slate-200 dark:border-slate-800 mb-4">
        <div className="w-8 h-8 rounded-lg bg-teal-500/10 text-teal-500 flex items-center justify-center">
          <Lightbulb className="w-5 h-5" />
        </div>
        <div>
          <h3 className="font-bold text-base text-slate-900 dark:text-white">
            Actionable Quality Recommendations
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Suggested physical adjustments & post-processing corrections
          </p>
        </div>
      </div>

      {isPristine ? (
        <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20 flex items-start gap-3">
          <CheckCircle2 className="w-5 h-5 text-emerald-500 shrink-0 mt-0.5" />
          <div>
            <h4 className="text-sm font-bold text-emerald-800 dark:text-emerald-300">
              Optimal Image Quality Confirmed
            </h4>
            <p className="text-xs text-emerald-700 dark:text-emerald-400 mt-1 leading-relaxed">
              This image meets high-fidelity optical and exposure standards. No remedial sharpness, illumination, or de-noising actions are required.
            </p>
          </div>
        </div>
      ) : (
        <div className="space-y-4">
          {safeIssues.map((issue, idx) => {
            const rawType = issue.type || (issue as any).issue_type || 'Unknown';
            const suggestion = getFixSuggestions(rawType);
            return (
              <div
                key={idx}
                className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/40 border border-slate-200 dark:border-slate-700/60"
              >
                <div className="flex items-center gap-2 mb-2">
                  <AlertTriangle className="w-4 h-4 text-amber-500" />
                  <h4 className="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider">
                    {suggestion.title}
                  </h4>
                  <span className="text-[10px] uppercase font-extrabold px-2 py-0.5 rounded bg-rose-500/10 text-rose-600 dark:text-rose-400 border border-rose-500/20 ml-auto">
                    {issue.severity || 'medium'} priority
                  </span>
                </div>

                <ul className="space-y-1.5 mt-2.5">
                  {suggestion.steps.map((step, sIdx) => (
                    <li key={sIdx} className="text-xs text-slate-600 dark:text-slate-300 flex items-start gap-2">
                      <ArrowRight className="w-3.5 h-3.5 text-teal-500 shrink-0 mt-0.5" />
                      <span>{step}</span>
                    </li>
                  ))}
                </ul>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
