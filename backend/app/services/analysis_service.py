import logging
import math
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import select, func, desc

from app.models.analysis import Analysis, DetectedIssue
from app.schemas.analysis import (
    AnalysisCreate,
    AnalysisSummaryResponse,
    AnalysisListResponse,
)

logger = logging.getLogger("visionguard.services.analysis")


class AnalysisService:
    """
    Persistence service handling database operations for image analyses and detected defects.
    """

    @staticmethod
    def create_analysis(db: Session, analysis_in: AnalysisCreate) -> Analysis:
        """
        Persists a new image analysis record along with any detected quality issues and heatmap metadata.
        """
        analysis = Analysis(
            original_filename=analysis_in.original_filename,
            stored_filename=analysis_in.stored_filename,
            file_type=analysis_in.file_type,
            file_size=analysis_in.file_size,
            image_width=analysis_in.image_width,
            image_height=analysis_in.image_height,
            quality_score=analysis_in.quality_score,
            quality_label=analysis_in.quality_label,
            overall_confidence=analysis_in.overall_confidence,
            processing_time_ms=analysis_in.processing_time_ms,
            model_version=analysis_in.model_version,
            image_statistics=analysis_in.image_statistics,
            explanation=analysis_in.explanation,
            heatmap_data=analysis_in.heatmap_data,
        )
        
        # Attach issues
        for issue_in in analysis_in.issues:
            issue = DetectedIssue(
                issue_type=issue_in.issue_type,
                severity=issue_in.severity,
                confidence=issue_in.confidence,
                score_or_measurement=issue_in.score_or_measurement,
                description=issue_in.description,
            )
            analysis.issues.append(issue)

        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        logger.info(f"Persisted analysis {analysis.id} for '{analysis.original_filename}' with {len(analysis.issues)} issues")
        return analysis

    @staticmethod
    def get_analysis_by_id(db: Session, analysis_id: str) -> Optional[Analysis]:
        """
        Retrieves a single analysis record by its primary key UUID.
        If heatmap_data is missing, attempts dynamic generation if the source image is available.
        """
        stmt = select(Analysis).where(Analysis.id == analysis_id)
        analysis = db.scalars(stmt).first()
        if analysis and not analysis.heatmap_data:
            try:
                from app.services.image_validator import ImageValidatorService
                from app.ml.heatmap_engine import HeatmapEngine
                upload_dir = ImageValidatorService.get_upload_directory()
                file_path = upload_dir / analysis.stored_filename
                if file_path.exists():
                    heatmap_meta = HeatmapEngine.create_and_save_heatmap(
                        image_path=file_path,
                        stored_filename=analysis.stored_filename
                    )
                    analysis.heatmap_data = heatmap_meta
                    db.add(analysis)
                    db.commit()
                    db.refresh(analysis)
            except Exception as e:
                logger.warning(f"Could not auto-generate missing heatmap for {analysis_id}: {e}")
        return analysis

    @staticmethod
    def list_analyses(
        db: Session,
        page: int = 1,
        page_size: int = 20,
        quality_label: Optional[str] = None,
        search: Optional[str] = None,
    ) -> AnalysisListResponse:
        """
        Retrieves a paginated list of analysis summary records with optional filters.
        """
        # Base queries
        query = select(Analysis)
        count_query = select(func.count(Analysis.id))

        # Apply filters
        if quality_label:
            query = query.where(Analysis.quality_label.ilike(f"%{quality_label}%"))
            count_query = count_query.where(Analysis.quality_label.ilike(f"%{quality_label}%"))

        if search:
            query = query.where(Analysis.original_filename.ilike(f"%{search}%"))
            count_query = count_query.where(Analysis.original_filename.ilike(f"%{search}%"))

        # Total count
        total = db.scalar(count_query) or 0
        total_pages = max(1, math.ceil(total / page_size))

        # Order and pagination
        offset = (page - 1) * page_size
        query = query.order_by(desc(Analysis.created_at)).offset(offset).limit(page_size)
        
        records = db.scalars(query).all()

        items = [
            AnalysisSummaryResponse(
                id=rec.id,
                original_filename=rec.original_filename,
                stored_filename=rec.stored_filename,
                file_type=rec.file_type,
                file_size=rec.file_size,
                image_width=rec.image_width,
                image_height=rec.image_height,
                quality_score=rec.quality_score,
                quality_label=rec.quality_label,
                overall_confidence=rec.overall_confidence,
                processing_time_ms=rec.processing_time_ms,
                model_version=rec.model_version,
                issues_count=len(rec.issues) if rec.issues else 0,
                created_at=rec.created_at,
            )
            for rec in records
        ]

        return AnalysisListResponse(
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
            items=items,
        )

    @staticmethod
    def delete_analysis(db: Session, analysis_id: str) -> bool:
        """
        Deletes an analysis record by ID.
        """
        analysis = AnalysisService.get_analysis_by_id(db, analysis_id)
        if not analysis:
            return False
        db.delete(analysis)
        db.commit()
        logger.info(f"Deleted analysis record {analysis_id}")
        return True
