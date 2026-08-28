from datetime import datetime
from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field, ConfigDict


# ==========================================
# Detected Issue Schemas
# ==========================================

class DetectedIssueBase(BaseModel):
    type: str = Field(..., alias="issue_type", description="Type of visual defect (e.g., blur, underexposure, overexposure, noise)")
    severity: str = Field(..., description="Severity level: low, medium, high")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence level between 0.0 and 1.0")
    measurement: float = Field(..., alias="score_or_measurement", description="Extracted numerical metric value")
    description: Optional[str] = Field(None, description="Human-readable explanation of defect")

    model_config = ConfigDict(populate_by_name=True, from_attributes=True)


class DetectedIssueCreate(BaseModel):
    issue_type: str
    severity: str
    confidence: float
    score_or_measurement: float
    description: Optional[str] = None


class DetectedIssueResponse(BaseModel):
    id: str
    analysis_id: str
    type: str = Field(default="defect", alias="issue_type")
    issue_type: str
    severity: str
    confidence: float
    measurement: float = Field(default=0.0, alias="score_or_measurement")
    score_or_measurement: float
    description: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


# ==========================================
# Spatial Heatmap & Localization Schemas
# ==========================================

class LocalizedDefectRegion(BaseModel):
    region_id: int = Field(..., description="Unique index of the localized patch")
    box_x: int = Field(..., description="Top-left X pixel coordinate")
    box_y: int = Field(..., description="Top-left Y pixel coordinate")
    width: int = Field(..., description="Patch width in pixels")
    height: int = Field(..., description="Patch height in pixels")
    quality_score: float = Field(..., description="Local patch quality score (0 - 100)")
    primary_defect: str = Field(..., description="Dominant local defect category")
    confidence: float = Field(..., description="Confidence of local defect prediction")
    severity: str = Field(..., description="Local severity: low | medium | high")


class HeatmapMetadata(BaseModel):
    heatmap_filename: str = Field(..., description="Filename of generated overlay heatmap")
    heatmap_url: str = Field(..., description="Direct URL to fetch the generated heatmap image")
    grid_size: str = Field(..., description="Grid dimension (e.g. 5x5)")
    min_local_score: float = Field(..., description="Lowest patch score detected in image")
    max_local_score: float = Field(..., description="Highest patch score detected in image")
    average_local_score: float = Field(..., description="Mean patch score across spatial grid")
    worst_regions: List[LocalizedDefectRegion] = Field(default_factory=list, description="Localized low-quality patch regions")
    localization_type: str = Field(default="Patch-based quality localization", description="Documentation label")


# ==========================================
# Explainable AI (XAI) Schemas
# ==========================================

class ContributingFactor(BaseModel):
    feature: str = Field(..., description="Technical feature name")
    meaning: str = Field(..., description="Functional domain meaning (sharpness, noise, exposure)")
    user_label: str = Field(..., description="Human-readable title")
    measured_value: float = Field(..., description="Directly measured value from OpenCV/NumPy")
    reference_nominal_value: float = Field(..., description="Nominal baseline value for pristine images")
    unit: str = Field(..., description="Unit or measurement scale")
    importance: float = Field(..., description="Random Forest feature importance weight")
    impact_score: float = Field(..., description="Normalized contribution score to final decision")
    direction: str = Field(..., description="suppressed | elevated | nominal")
    user_friendly_explanation: str = Field(..., description="Plain-English explanation")


class ExplanationPayload(BaseModel):
    """Grounded, deterministic explainability report."""
    top_contributing_factors: List[ContributingFactor] = Field(default_factory=list, description="Top influential metrics")
    summary: str = Field(..., description="Natural language decision summary")
    technical_statistics: Dict[str, float] = Field(..., description="All extracted raw feature values")
    model_decision: Optional[Dict[str, Any]] = Field(None, description="Detailed model inference breakdown")


# ==========================================
# Full Analysis Response Schema
# ==========================================

class IssueOutput(BaseModel):
    type: str = Field(..., description="Type of detected defect (e.g. blur, noise, underexposure)")
    severity: str = Field(..., description="Severity level: low | medium | high")
    confidence: float = Field(..., description="Confidence probability (0.0 - 1.0)")
    measurement: float = Field(..., description="Extracted numerical feature score")
    description: Optional[str] = Field(None, description="Human-readable explanation")


class TimingBreakdown(BaseModel):
    validation_ms: float
    feature_extraction_ms: float
    ml_inference_ms: float
    heatmap_generation_ms: Optional[float] = None
    total_ms: float


class AnalysisOutputResponse(BaseModel):
    """
    Standardized production image analysis result output with spatial heatmap and XAI explanation.
    """
    id: Optional[str] = Field(None, description="Database record ID if persisted")
    original_filename: str = Field(..., description="Original user filename")
    stored_filename: str = Field(..., description="Stored safe UUID filename")
    image_url: Optional[str] = Field(None, description="Direct URL to view the uploaded original image")
    quality_score: float = Field(..., ge=0.0, le=100.0, description="Overall continuous quality score (0 - 100)")
    quality_label: str = Field(..., description="ACCEPTABLE | DEGRADED | DEFECTIVE")
    overall_confidence: float = Field(..., ge=0.0, le=1.0, description="Model prediction confidence")
    issues: List[IssueOutput] = Field(default_factory=list, description="List of detected visual defects")
    statistics: Dict[str, Any] = Field(..., description="Extracted 15-D computer vision features")
    explanation: Dict[str, Any] = Field(..., description="Explainable decision rationale & feature attribution")
    heatmap: Optional[HeatmapMetadata] = Field(None, description="Spatial quality heatmap and localized problem regions")
    processing_time_ms: float = Field(..., description="Total pipeline latency in milliseconds")
    model_version: str = Field(..., description="Model version used for assessment")
    timing_breakdown: Optional[TimingBreakdown] = Field(None, description="Per-stage latency breakdown")


# ==========================================
# Persistence & History Schemas
# ==========================================

class AnalysisBase(BaseModel):
    original_filename: str
    stored_filename: str
    file_type: str
    file_size: int
    image_width: int
    image_height: int
    quality_score: float
    quality_label: str
    overall_confidence: float
    processing_time_ms: float
    model_version: str = "v1.0.0"
    image_statistics: Optional[Dict[str, Any]] = None
    explanation: Optional[Dict[str, Any]] = None
    heatmap_data: Optional[Dict[str, Any]] = None


class AnalysisCreate(AnalysisBase):
    issues: List[DetectedIssueCreate] = Field(default_factory=list)


class AnalysisSummaryResponse(BaseModel):
    """Compact analysis response item for listing."""
    id: str
    original_filename: str
    stored_filename: str
    file_type: str
    file_size: int
    image_width: int
    image_height: int
    quality_score: float
    quality_label: str
    overall_confidence: float
    processing_time_ms: float
    model_version: str
    issues_count: int = Field(default=0)
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AnalysisDetailResponse(AnalysisBase):
    """Comprehensive analysis response including related issues, metrics, and heatmap."""
    id: str
    created_at: datetime
    issues: List[DetectedIssueResponse] = Field(default_factory=list)
    heatmap: Optional[HeatmapMetadata] = None

    model_config = ConfigDict(from_attributes=True)


class AnalysisListResponse(BaseModel):
    """Paginated list of analysis records."""
    total: int
    page: int
    page_size: int
    total_pages: int
    items: List[AnalysisSummaryResponse]
