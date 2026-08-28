import logging
from typing import List
from fastapi import APIRouter, Depends, File, UploadFile, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.image_analysis_service import ImageAnalysisService
from app.services.batch_analysis_service import BatchAnalysisService
from app.schemas.analysis import AnalysisOutputResponse
from app.schemas.batch import BatchAnalysisResponse

logger = logging.getLogger("visionguard.api.analyze")

router = APIRouter(prefix="/analyze", tags=["Image Analysis"])


@router.post(
    "",
    response_model=AnalysisOutputResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze Single Image Quality & Detect Defects",
    description="Full production pipeline: multi-stage validation -> OpenCV feature extraction -> Local ML inference -> Issue & severity detection -> Explainability attribution -> Spatial quality heatmap -> Database persistence.",
    responses={
        200: {"description": "Image successfully analyzed and quality report generated."},
        400: {"description": "Corrupted, empty, or unreadable image file."},
        413: {"description": "File exceeds maximum upload size limit."},
        415: {"description": "Unsupported media type / invalid magic byte signature."},
    }
)
async def analyze_single_image(
    file: UploadFile = File(..., description="Image file to analyze (JPEG, PNG, WEBP)"),
    db: Session = Depends(get_db),
) -> AnalysisOutputResponse:
    """
    Accepts an uploaded image, executes local Computer Vision feature extraction,
    runs local Machine Learning inference, detects defects, calculates severity and
    explainability, generates a spatial heatmap, and persists the result.
    """
    result = await ImageAnalysisService.analyze_image(file=file, db=db, generate_heatmap=True)
    return AnalysisOutputResponse(**result)


@router.post(
    "/batch",
    response_model=BatchAnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Batch Image Quality Assessment & Defect Detection",
    description="Analyzes multiple uploaded images in a single request with per-file fault tolerance, individual error reporting, and aggregated batch statistics.",
    responses={
        200: {"description": "Batch processing completed with summary and per-file results."},
        400: {"description": "Batch is empty or exceeds maximum batch size limit."},
    }
)
async def analyze_batch_images(
    files: List[UploadFile] = File(..., description="List of image files to analyze (up to MAX_BATCH_SIZE)"),
    generate_heatmaps: bool = Query(default=True, description="Whether to generate spatial heatmaps for each valid image"),
    db: Session = Depends(get_db),
) -> BatchAnalysisResponse:
    """
    Processes multiple image files in a fault-tolerant batch, returning
    aggregated counts, average quality score, individual results, and error details.
    """
    return await BatchAnalysisService.process_batch(
        files=files,
        db=db,
        generate_heatmaps=generate_heatmaps
    )
