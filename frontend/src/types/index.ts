export interface IssueDetail {
  type: string;
  severity: 'low' | 'medium' | 'high';
  confidence: number;
  measurement: number;
  description?: string;
}

export interface ContributingFactor {
  feature: string;
  meaning: string;
  user_label: string;
  measured_value: number;
  reference_nominal_value: number;
  unit: string;
  importance: number;
  impact_score: number;
  direction: 'suppressed' | 'elevated' | 'nominal';
  user_friendly_explanation: string;
}

export interface LocalizedDefectRegion {
  region_id: number;
  box_x: number;
  box_y: number;
  width: number;
  height: number;
  quality_score: number;
  primary_defect: string;
  confidence: number;
  severity: string;
}

export interface HeatmapMetadata {
  heatmap_filename: string;
  heatmap_url: string;
  grid_size: string;
  min_local_score: number;
  max_local_score: number;
  average_local_score: number;
  worst_regions: LocalizedDefectRegion[];
  localization_type: string;
}

export interface ModelDecision {
  primary_defect_class: string;
  classification_confidence: number;
  predicted_quality_score: number;
  assigned_quality_label: string;
  class_probabilities: Record<string, number>;
}

export interface ExplanationPayload {
  top_contributing_factors: ContributingFactor[];
  all_evaluated_factors?: ContributingFactor[];
  summary: string;
  technical_statistics: Record<string, number>;
  model_decision?: ModelDecision;
}

export interface TimingBreakdown {
  validation_ms: number;
  feature_extraction_ms: number;
  ml_inference_ms: number;
  heatmap_generation_ms?: number;
  total_ms: number;
}

export interface AnalysisResult {
  id?: string;
  original_filename: string;
  stored_filename: string;
  image_url?: string;
  quality_score: number;
  quality_label: 'ACCEPTABLE' | 'DEGRADED' | 'DEFECTIVE' | string;
  overall_confidence: number;
  issues: IssueDetail[];
  statistics: Record<string, number>;
  explanation: ExplanationPayload;
  heatmap?: HeatmapMetadata;
  processing_time_ms: number;
  model_version: string;
  timing_breakdown?: TimingBreakdown;
}

export interface BatchItemResult {
  original_filename: string;
  status: 'success' | 'failed';
  result?: AnalysisResult;
  error?: string;
  status_code?: number;
}

export interface BatchSummary {
  total_files: number;
  successful_analyses: number;
  failed_analyses: number;
  acceptable_count: number;
  degraded_count: number;
  defective_count: number;
  average_quality_score: number;
  total_processing_time_ms: number;
}

export interface BatchAnalysisResponse {
  summary: BatchSummary;
  items: BatchItemResult[];
}

export interface AnalysisSummaryItem {
  id: string;
  original_filename: string;
  stored_filename: string;
  file_type: string;
  file_size: number;
  image_width: number;
  image_height: number;
  quality_score: number;
  quality_label: string;
  overall_confidence: number;
  processing_time_ms: number;
  model_version: string;
  issues_count: number;
  created_at: string;
}

export interface AnalysisListResponse {
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  items: AnalysisSummaryItem[];
}
