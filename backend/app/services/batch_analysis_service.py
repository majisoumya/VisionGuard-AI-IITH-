import logging
import time
from typing import List
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.services.image_analysis_service import ImageAnalysisService
from app.schemas.batch import BatchItemResult, BatchSummary, BatchAnalysisResponse
from app.schemas.analysis import AnalysisOutputResponse

logger = logging.getLogger("visionguard.services.batch")


class BatchAnalysisService:
    """
    Orchestrates batch image evaluation with fault tolerance, per-file isolation,
    aggregated metrics calculation, and database persistence.
    """

    @classmethod
    async def process_batch(
        cls,
        files: List[UploadFile],
        db: Session,
        generate_heatmaps: bool = True
    ) -> BatchAnalysisResponse:
        """
        Processes an incoming batch of uploaded images sequentially/concurrently.
        Guarantees that individual file failures do not crash or abort the batch.
        """
        settings = get_settings()
        start_time = time.perf_counter()
        
        if not files:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Batch request is empty. Please provide at least one image file."
            )

        if len(files) > settings.MAX_BATCH_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Batch size ({len(files)}) exceeds maximum allowed limit of {settings.MAX_BATCH_SIZE} files per request."
            )

        logger.info(f"Initiating batch processing for {len(files)} uploaded files...")

        results: List[BatchItemResult] = []
        successful_scores: List[float] = []
        acceptable_count = 0
        degraded_count = 0
        defective_count = 0

        for file in files:
            orig_name = file.filename or "unknown_image"
            try:
                # Process single image with validation, CV, ML, heatmap, and persistence
                analysis_dict = await ImageAnalysisService.analyze_image(
                    file=file,
                    db=db,
                    generate_heatmap=generate_heatmaps
                )

                analysis_output = AnalysisOutputResponse(**analysis_dict)
                results.append(BatchItemResult(
                    original_filename=orig_name,
                    status="success",
                    result=analysis_output,
                    status_code=200
                ))

                # Update aggregates
                score = analysis_output.quality_score
                label = analysis_output.quality_label
                successful_scores.append(score)

                if label == "ACCEPTABLE":
                    acceptable_count += 1
                elif label == "DEGRADED":
                    degraded_count += 1
                else:
                    defective_count += 1

            except HTTPException as http_exc:
                logger.warning(f"File '{orig_name}' failed validation/analysis: {http_exc.detail}")
                results.append(BatchItemResult(
                    original_filename=orig_name,
                    status="failed",
                    error=str(http_exc.detail),
                    status_code=http_exc.status_code
                ))
            except Exception as exc:
                logger.error(f"Unexpected error processing '{orig_name}': {exc}", exc_info=True)
                results.append(BatchItemResult(
                    original_filename=orig_name,
                    status="failed",
                    error="Internal server error during image analysis.",
                    status_code=500
                ))

        total_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
        successful_count = len(successful_scores)
        failed_count = len(files) - successful_count
        avg_score = round(float(sum(successful_scores) / successful_count), 2) if successful_count > 0 else 0.0

        summary = BatchSummary(
            total_files=len(files),
            successful_analyses=successful_count,
            failed_analyses=failed_count,
            acceptable_count=acceptable_count,
            degraded_count=degraded_count,
            defective_count=defective_count,
            average_quality_score=avg_score,
            total_processing_time_ms=total_time_ms
        )

        logger.info(
            f"Batch completed: {successful_count}/{len(files)} successful, {failed_count} failed. "
            f"Avg Score: {avg_score}, Total Time: {total_time_ms}ms"
        )

        return BatchAnalysisResponse(
            summary=summary,
            items=results
        )
