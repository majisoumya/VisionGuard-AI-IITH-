from typing import List, Optional
from pydantic import BaseModel, Field
from app.schemas.analysis import AnalysisOutputResponse


class BatchItemResult(BaseModel):
    """Individual file outcome within a batch analysis request."""
    original_filename: str = Field(..., description="Uploaded file name")
    status: str = Field(..., description="Status: 'success' | 'failed'")
    result: Optional[AnalysisOutputResponse] = Field(None, description="Complete analysis result if successful")
    error: Optional[str] = Field(None, description="Error message if validation or analysis failed")
    status_code: Optional[int] = Field(None, description="HTTP status code for the individual file (e.g. 200, 400, 415)")


class BatchSummary(BaseModel):
    """Aggregated batch statistics."""
    total_files: int = Field(..., ge=0, description="Total files received in the batch")
    successful_analyses: int = Field(..., ge=0, description="Number of successfully processed images")
    failed_analyses: int = Field(..., ge=0, description="Number of rejected or failed files")
    acceptable_count: int = Field(..., ge=0, description="Number of images labeled ACCEPTABLE")
    degraded_count: int = Field(..., ge=0, description="Number of images labeled DEGRADED")
    defective_count: int = Field(..., ge=0, description="Number of images labeled DEFECTIVE")
    average_quality_score: float = Field(..., ge=0.0, le=100.0, description="Mean quality score of successful analyses")
    total_processing_time_ms: float = Field(..., ge=0.0, description="Total batch execution time in milliseconds")


class BatchAnalysisResponse(BaseModel):
    """Full batch analysis response payload."""
    summary: BatchSummary = Field(..., description="High-level batch summary metrics")
    items: List[BatchItemResult] = Field(..., description="Detailed individual results for each file in the batch")
