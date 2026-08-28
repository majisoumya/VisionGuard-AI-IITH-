from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.analysis_service import AnalysisService
from app.schemas.analysis import (
    AnalysisListResponse,
    AnalysisDetailResponse,
)

router = APIRouter(prefix="/analyses", tags=["Analyses"])


@router.get(
    "",
    response_model=AnalysisListResponse,
    status_code=status.HTTP_200_OK,
    summary="List Analysis History",
    description="Retrieve a paginated history of image quality and defect assessment results.",
)
def list_analyses(
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    quality_label: Optional[str] = Query(default=None, description="Filter by quality label (e.g., Good, Poor)"),
    search: Optional[str] = Query(default=None, description="Search by original filename"),
    db: Session = Depends(get_db),
) -> AnalysisListResponse:
    """
    Returns a paginated list of previous image evaluations.
    """
    return AnalysisService.list_analyses(
        db=db,
        page=page,
        page_size=page_size,
        quality_label=quality_label,
        search=search,
    )


@router.get(
    "/{analysis_id}",
    response_model=AnalysisDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Analysis by ID",
    description="Retrieve full details for a specific analysis, including detected defects, metrics, explanations, and spatial heatmap.",
)
def get_analysis(
    analysis_id: str,
    db: Session = Depends(get_db),
) -> AnalysisDetailResponse:
    """
    Returns complete details of a specific image evaluation record including heatmap.
    """
    analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis with ID '{analysis_id}' not found.",
        )
    
    return AnalysisDetailResponse(
        id=analysis.id,
        original_filename=analysis.original_filename,
        stored_filename=analysis.stored_filename,
        file_type=analysis.file_type,
        file_size=analysis.file_size,
        image_width=analysis.image_width,
        image_height=analysis.image_height,
        quality_score=analysis.quality_score,
        quality_label=analysis.quality_label,
        overall_confidence=analysis.overall_confidence,
        processing_time_ms=analysis.processing_time_ms,
        model_version=analysis.model_version,
        image_statistics=analysis.image_statistics,
        explanation=analysis.explanation,
        heatmap_data=analysis.heatmap_data,
        heatmap=analysis.heatmap_data,
        created_at=analysis.created_at,
        issues=analysis.issues,
    )


@router.delete(
    "/{analysis_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete Analysis",
    description="Deletes an analysis record and its associated detected issues.",
)
def delete_analysis(
    analysis_id: str,
    db: Session = Depends(get_db),
):
    """
    Deletes an analysis entry from the database.
    """
    deleted = AnalysisService.delete_analysis(db, analysis_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis with ID '{analysis_id}' not found.",
        )
    return None


@router.get(
    "/media/{filename}",
    summary="Serve Uploaded Image or Heatmap Overlay",
    description="Returns the raw image or generated heatmap overlay file with on-the-fly regeneration fallback.",
)
def get_media_file(filename: str):
    """
    Safely serves an image file or heatmap overlay from the uploads storage.
    """
    from pathlib import Path
    from fastapi.responses import FileResponse
    from app.services.image_validator import ImageValidatorService

    # Prevent path traversal
    safe_name = Path(filename).name
    upload_dir = ImageValidatorService.get_upload_directory()
    file_path = upload_dir / safe_name

    if not file_path.exists() or not file_path.is_file():
        # If this is a heatmap image, dynamically regenerate it from the stored source image
        if safe_name.startswith("heatmap_"):
            source_filename = safe_name.replace("heatmap_", "")
            source_path = upload_dir / source_filename
            if source_path.exists():
                try:
                    from app.ml.heatmap_engine import HeatmapEngine
                    HeatmapEngine.create_and_save_heatmap(
                        image_path=source_path,
                        stored_filename=source_filename
                    )
                except Exception:
                    pass

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Media file '{safe_name}' not found.",
        )

    # Determine MIME type
    ext = file_path.suffix.lower()
    media_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
    }
    content_type = media_types.get(ext, "application/octet-stream")
    return FileResponse(file_path, media_type=content_type)
